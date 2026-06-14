from django.conf import settings
from django.core.management.base import BaseCommand

from football.services import import_competition, save_matches, save_teams
from tools.client import FootballDataClient


class Command(BaseCommand):
    help = "Sync competition, teams and matches from football-data.org"

    def add_arguments(self, parser):
        parser.add_argument(
            "--competition-id",
            type=int,
            default=2000,
            help="football-data.org competition ID (default: 2000 = FIFA World Cup)",
        )

    def handle(self, *args, **options):
        competition_id = options["competition_id"]
        client = FootballDataClient(api_key=settings.FD_API_KEY)

        self.stdout.write(f"Fetching teams for competition {competition_id}...")
        teams_data = client.get_teams(competition_id)
        if not teams_data:
            self.stderr.write("Failed to fetch teams. Aborting.")
            return

        competition = import_competition(teams_data)
        self.stdout.write(
            f"Competition: {competition.name} ({competition.start_date} — {competition.end_date})"
        )

        teams, teams_created, teams_updated = save_teams(teams_data, competition)
        self.stdout.write(f"Teams: {teams_created} created, {teams_updated} updated.")

        self.stdout.write("Fetching matches...")
        matches_data = client.get_matches(competition_id)
        if not matches_data:
            self.stderr.write("Failed to fetch matches. Aborting.")
            return

        matches, matches_created, matches_updated = save_matches(
            matches_data, competition
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Matches: {matches_created} created, {matches_updated} updated."
            )
        )
