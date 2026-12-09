
from django.utils import timezone
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .forms import VoterRegistrationForm
from .models import VoterProfile
from voting.models import Candidate, Vote, Election


def register_voter(request):

    if request.method == "POST":
        form = VoterRegistrationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Registration successful! "
                "Your eligibility is pending admin approval."
            )

            return redirect("accounts:register")

    else:
        form = VoterRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


def voter_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            try:
                voter = VoterProfile.objects.get(user=user)

            except VoterProfile.DoesNotExist:
                messages.error(
                    request,
                    "Voter profile not found."
                )
                return redirect("accounts:login")

            if not voter.is_eligible:
                messages.warning(
                    request,
                    "Your account is pending admin approval."
                )
                return redirect("accounts:login")

            login(request, user)

            return redirect("accounts:voter_dashboard")

        else:
            messages.error(
                request,
                "Invalid username or password."
            )

    return render(request, "accounts/login.html")


@login_required
def voter_dashboard(request):

    try:
        voter = VoterProfile.objects.get(user=request.user)

    except VoterProfile.DoesNotExist:
        logout(request)
        return redirect("accounts:login")

    if not voter.is_eligible:
        logout(request)
        messages.warning(
            request,
            "Your account is not approved."
        )
        return redirect("accounts:login")

    current_time = timezone.now()

    # Election status notifications
    election_notifications = Election.objects.filter(
        status__in=["ACTIVE", "CLOSED"]
    ).order_by("-start_date")

    # Get upcoming elections
    upcoming_elections = Election.objects.filter(
        status="ACTIVE",
        start_date__gt=current_time
    ).order_by("start_date")

    # Get closed elections
    closed_elections = Election.objects.filter(
        status="CLOSED"
    ).order_by("-end_date")

    # Get candidates from currently active elections
    candidates = Candidate.objects.filter(
        election__status="ACTIVE",
        election__start_date__lte=current_time,
        election__end_date__gte=current_time
    ).select_related("election")

    # Get elections in which this voter has already voted
    voted_election_ids = list(
        Vote.objects.filter(
            voter=request.user
        ).values_list("election_id", flat=True)
    )

    return render(
        request,
        "accounts/voter_dashboard.html",
        {
            "voter": voter,
            "candidates": candidates,
            "voted_election_ids": voted_election_ids,
            "upcoming_elections": upcoming_elections,
            "closed_elections": closed_elections,
            "election_notifications": election_notifications,
            "current_time": current_time,
        }
    )


@login_required
def voting_history(request):

    voting_records = Vote.objects.filter(
        voter=request.user
    ).select_related(
        "election",
        "candidate"
    ).order_by("-voted_at")

    return render(
        request,
        "accounts/voting_history.html",
        {
            "voting_records": voting_records
        }
    )


def voter_logout(request):

    logout(request)

    return redirect("accounts:login")
