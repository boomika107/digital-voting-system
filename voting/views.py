
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import VoterProfile

from .forms import ElectionForm, CandidateForm
from .anomaly_detection import detect_voting_anomalies
from .models import Candidate, Vote, Election, AuditLog


# AUDIT LOG HELPER
def create_audit_log(request, action, description):
    """
    Save an activity record for auditing.
    """
    ip_address = request.META.get("REMOTE_ADDR")

    AuditLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        action=action,
        description=description,
        ip_address=ip_address
    )


# CAST VOTE
@login_required
@require_POST
def cast_vote(request, candidate_id):

    try:
        voter = VoterProfile.objects.get(user=request.user)

    except VoterProfile.DoesNotExist:
        messages.error(request, "Voter profile not found.")
        return redirect("accounts:login")

    if not voter.is_eligible:
        messages.error(request, "You are not approved to vote.")
        return redirect("accounts:voter_dashboard")

    candidate = get_object_or_404(Candidate, id=candidate_id)

    election = candidate.election

    if election is None:
        messages.error(
            request,
            "This candidate is not assigned to an election."
        )
        return redirect("accounts:voter_dashboard")

    if election.status != "ACTIVE":
        messages.error(
            request,
            "This election is not currently active."
        )
        return redirect("accounts:voter_dashboard")

    current_time = timezone.now()

    if current_time < election.start_date:
        messages.error(
            request,
            "This election has not started yet."
        )
        return redirect("accounts:voter_dashboard")

    if current_time > election.end_date:
        messages.error(
            request,
            "This election has already ended."
        )
        return redirect("accounts:voter_dashboard")

    if Vote.objects.filter(
        voter=request.user,
        election=election
    ).exists():

        messages.warning(
            request,
            "You have already voted in this election."
        )
        return redirect("accounts:voter_dashboard")

    try:
        with transaction.atomic():

            Vote.objects.create(
                voter=request.user,
                election=election,
                candidate=candidate
            )

            create_audit_log(
                request,
                "VOTE_CAST",
                f"Voter submitted a vote in election: {election.title}"
            )

        messages.success(
            request,
            "Your vote was recorded successfully!"
        )

    except IntegrityError:
        messages.warning(
            request,
            "You have already voted in this election."
        )

    return redirect("accounts:voter_dashboard")


# ELECTION RESULTS
@login_required
def election_results(request, election_id):

    election = get_object_or_404(Election, id=election_id)

    if election.status != "CLOSED":
        messages.info(
            request,
            "Results will be available after the election closes."
        )
        return redirect("accounts:voter_dashboard")

    total_votes = Vote.objects.filter(
        election=election
    ).count()

    candidates = Candidate.objects.filter(
        election=election
    ).annotate(
        vote_count=Count("vote")
    ).order_by("-vote_count")

    results = []

    for candidate in candidates:

        percentage = 0

        if total_votes > 0:
            percentage = round(
                candidate.vote_count / total_votes * 100,
                2
            )

        results.append({
            "candidate": candidate,
            "vote_count": candidate.vote_count,
            "percentage": percentage,
        })

    return render(
        request,
        "voting/results.html",
        {
            "election": election,
            "results": results,
            "total_votes": total_votes,
        }
    )


# ADMIN ANALYTICS DASHBOARD
@staff_member_required
def admin_dashboard(request):

    total_voters = User.objects.filter(
        voterprofile__isnull=False
    ).count()

    approved_voters = VoterProfile.objects.filter(
        is_eligible=True
    ).count()

    pending_voters = VoterProfile.objects.filter(
        is_eligible=False
    ).count()

    total_elections = Election.objects.count()

    active_elections = Election.objects.filter(
        status="ACTIVE"
    ).count()

    closed_elections = Election.objects.filter(
        status="CLOSED"
    ).count()

    total_candidates = Candidate.objects.count()

    total_votes = Vote.objects.count()

    context = {
        "total_voters": total_voters,
        "approved_voters": approved_voters,
        "pending_voters": pending_voters,
        "total_elections": total_elections,
        "active_elections": active_elections,
        "closed_elections": closed_elections,
        "total_candidates": total_candidates,
        "total_votes": total_votes,
    }

    return render(
        request,
        "voting/admin_dashboard.html",
        context
    )


# MANAGE VOTERS
@staff_member_required
def manage_voters(request):

    voters = VoterProfile.objects.select_related(
        "user"
    ).all().order_by("-created_at")

    return render(
        request,
        "voting/manage_voters.html",
        {"voters": voters}
    )


# UPDATE VOTER STATUS
@staff_member_required
@require_POST
def update_voter_status(request, voter_id):

    voter = get_object_or_404(VoterProfile, id=voter_id)

    action = request.POST.get("action")

    if action == "approve":

        voter.is_eligible = True
        voter.save()

        create_audit_log(
            request,
            "VOTER_APPROVED",
            f"Admin approved voter: {voter.user.username}"
        )

        messages.success(
            request,
            "Voter approved successfully."
        )

    elif action == "reject":

        voter.is_eligible = False
        voter.save()

        create_audit_log(
            request,
            "VOTER_REJECTED",
            f"Admin rejected voter eligibility: {voter.user.username}"
        )

        messages.warning(
            request,
            "Voter eligibility rejected."
        )

    else:

        messages.error(
            request,
            "Invalid action."
        )

    return redirect("voting:manage_voters")


# MANAGE ELECTIONS
@staff_member_required
def manage_elections(request):

    elections = Election.objects.all().order_by("-id")

    return render(
        request,
        "voting/manage_elections.html",
        {"elections": elections}
    )


# EDIT ELECTION
@staff_member_required
def edit_election(request, election_id):

    election = get_object_or_404(Election, id=election_id)

    if request.method == "POST":

        form = ElectionForm(
            request.POST,
            instance=election
        )

        if form.is_valid():

            updated_election = form.save()

            create_audit_log(
                request,
                "ELECTION_UPDATED",
                f"Admin updated election: {updated_election.title}"
            )

            messages.success(
                request,
                "Election updated successfully."
            )

            return redirect("voting:manage_elections")

    else:

        form = ElectionForm(instance=election)

    return render(
        request,
        "voting/edit_election.html",
        {
            "form": form,
            "election": election
        }
    )


# UPDATE ELECTION STATUS
@staff_member_required
@require_POST
def update_election_status(request, election_id):

    election = get_object_or_404(Election, id=election_id)

    action = request.POST.get("action")

    if action == "activate":

        election.status = "ACTIVE"
        election.save()

        create_audit_log(
            request,
            "ELECTION_ACTIVATED",
            f"Admin activated election: {election.title}"
        )

        messages.success(
            request,
            "Election activated successfully."
        )

    elif action == "close":

        election.status = "CLOSED"
        election.save()

        create_audit_log(
            request,
            "ELECTION_CLOSED",
            f"Admin closed election: {election.title}"
        )

        messages.success(
            request,
            "Election closed successfully."
        )

    elif action == "draft":

        election.status = "DRAFT"
        election.save()

        create_audit_log(
            request,
            "ELECTION_MOVED_TO_DRAFT",
            f"Admin moved election to Draft: {election.title}"
        )

        messages.success(
            request,
            "Election moved to Draft."
        )

    else:

        messages.error(
            request,
            "Invalid election action."
        )

    return redirect("voting:manage_elections")


# MANAGE CANDIDATES
@staff_member_required
def manage_candidates(request):

    if request.method == "POST":

        form = CandidateForm(request.POST)

        if form.is_valid():

            candidate = form.save()

            create_audit_log(
                request,
                "CANDIDATE_CREATED",
                f"Admin added candidate: {candidate.name}"
            )

            messages.success(
                request,
                "Candidate added successfully."
            )

            return redirect("voting:manage_candidates")

    else:

        form = CandidateForm()

    candidates = Candidate.objects.select_related(
        "election"
    ).all().order_by("-id")

    return render(
        request,
        "voting/manage_candidates.html",
        {
            "form": form,
            "candidates": candidates
        }
    )


# EDIT CANDIDATE
@staff_member_required
def edit_candidate(request, candidate_id):

    candidate = get_object_or_404(Candidate, id=candidate_id)

    if request.method == "POST":

        form = CandidateForm(
            request.POST,
            instance=candidate
        )

        if form.is_valid():

            updated_candidate = form.save()

            create_audit_log(
                request,
                "CANDIDATE_UPDATED",
                f"Admin updated candidate: {updated_candidate.name}"
            )

            messages.success(
                request,
                "Candidate updated successfully."
            )

            return redirect("voting:manage_candidates")

    else:

        form = CandidateForm(instance=candidate)

    return render(
        request,
        "voting/edit_candidate.html",
        {
            "form": form,
            "candidate": candidate
        }
    )


# DELETE CANDIDATE
@staff_member_required
@require_POST
def delete_candidate(request, candidate_id):

    candidate = get_object_or_404(Candidate, id=candidate_id)

    if Vote.objects.filter(candidate=candidate).exists():

        messages.error(
            request,
            "Cannot delete this candidate because votes have already been recorded."
        )

    else:

        candidate_name = candidate.name

        candidate.delete()

        create_audit_log(
            request,
            "CANDIDATE_DELETED",
            f"Admin deleted candidate: {candidate_name}"
        )

        messages.success(
            request,
            "Candidate deleted successfully."
        )

    return redirect("voting:manage_candidates")


# AI ANOMALY DETECTION DASHBOARD
@staff_member_required
def ai_anomaly_dashboard(request):

    elections = Election.objects.all().order_by("-id")

    selected_election_id = request.GET.get("election")

    if selected_election_id:

        selected_election = get_object_or_404(
            Election,
            id=selected_election_id
        )

    else:

        selected_election = elections.first()

    analysis = None

    if selected_election:

        analysis = detect_voting_anomalies(
            selected_election.id
        )

    context = {
        "elections": elections,
        "selected_election": selected_election,
        "analysis": analysis,
    }

    return render(
        request,
        "voting/ai_anomaly_dashboard.html",
        context
    )
# AUDIT LOGS
@staff_member_required
def audit_logs(request):

    logs = AuditLog.objects.select_related(
        "user"
    ).all().order_by("-timestamp")

    context = {
        "logs": logs,
    }

    return render(
        request,
        "voting/audit_logs.html",
        context
    )
