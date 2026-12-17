import datetime

import pytz
from errbot import BotPlugin, botcmd

FMT = "%Y-%m-%d %H:%M:%S %Z%z"


def find_tz(city):
    for timezone in pytz.all_timezones:
        if city in timezone:
            return timezone
    return None


def get_all_tznames():
    country_timezones = {}
    for country, tzlist in pytz.country_timezones.items():
        country_name = pytz.country_names[country]
        country_timezones[country_name] = [timezone.rpartition("/")[2].replace("_", " ") for timezone in tzlist]
    return country_timezones


class TimeBot(BotPlugin):
    """Shows the current time for a given city."""

    @botcmd(split_args_with=" ")
    def time(self, msg, args):
        """Shows the current time for given city.
        Example: !time San Francisco
        """
        args = [arg for arg in args if arg]
        if not args:
            return "Am I supposed to guess the location?..."

        if len(args) == 1 and args[0].lower() == "utc":
            tz_name = "UTC"
        else:
            city = "_".join(word.capitalize() for word in args)
            tz_name = find_tz(city)

        if not tz_name:
            return "Sorry cannot find this city, you can list them with !tzlist"

        tz = pytz.timezone(tz_name)
        local_time = datetime.datetime.now(tz)
        return f"Current time in {tz_name}: {local_time.strftime(FMT)}"

    @botcmd
    def tzlist(self, msg, args):
        """List all the known cities"""
        country_timezones = get_all_tznames()
        lines = []
        for country in sorted(country_timezones):
            lines.append(f"{country}:")
            for city in sorted(country_timezones[country]):
                lines.append(f"\t{city}")
        return "\n".join(lines) + "\n" if lines else ""
