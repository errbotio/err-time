import importlib.metadata
import re
from pathlib import Path

import pytest
from errbot.utils import entry_point_plugins, find_roots

from timebot.timebot import find_tz, get_all_tznames

pytest_plugins = ["errbot.backends.test"]


class TestPackaging:
    def test_entry_point_registered(self):
        eps = importlib.metadata.entry_points(group="errbot.plugins")
        names = [ep.name for ep in eps]
        assert "timebot" in names

        ep = next(ep for ep in eps if ep.name == "timebot")
        plugin_cls = ep.load()
        assert plugin_cls.__name__ == "TimeBot"

    def test_entry_point_discovers_plug_file(self):
        paths = entry_point_plugins("errbot.plugins")
        plug_files = [Path(p) / "timebot.plug" for p in paths if (Path(p) / "timebot.plug").exists()]
        assert plug_files, "Expected timebot.plug to be discoverable via errbot.plugins entry point"

    def test_repo_root_discovers_plug_file(self):
        repo_root = Path(__file__).resolve().parent.parent
        roots = find_roots(str(repo_root))
        expected = str(repo_root / "src" / "timebot")
        assert expected in roots


class TestHelpers:
    @pytest.mark.parametrize(
        ("city", "expected"),
        [
            ("New_York", "America/New_York"),
            ("London", "Europe/London"),
            ("Tokyo", "Asia/Tokyo"),
            ("Nonexistent_City", None),
        ],
    )
    def test_find_tz(self, city, expected):
        assert find_tz(city) == expected

    def test_get_all_tznames(self):
        tznames = get_all_tznames()
        assert "United States" in tznames
        assert "New York" in tznames["United States"]
        assert "Tokyo" in tznames["Japan"]


class TestTimeBot:
    def test_plugin_loads_and_shows_in_status(self, testbot):
        testbot.push_message("!status plugins")
        assert "TimeBot" in testbot.pop_message()

    def test_help_lists_commands(self, testbot):
        testbot.push_message("!help TimeBot")
        response = testbot.pop_message()
        assert "time" in response
        assert "tzlist" in response

    def test_tzlist(self, testbot):
        testbot.push_message("!tzlist")
        response = testbot.pop_message()
        assert "United States:" in response
        assert "New York" in response

    def test_time(self, testbot):
        testbot.push_message("!time new york")
        response = testbot.pop_message()
        assert re.match(r"Current time in America/New_York: \d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \S+[+-]\d{4}", response)

    def test_time_single_word(self, testbot):
        testbot.push_message("!time london")
        assert "Current time in Europe/London: " in testbot.pop_message()

    @pytest.mark.parametrize("cmd", ["!time utc", "!time UTC"])
    def test_time_utc(self, testbot, cmd):
        testbot.push_message(cmd)
        response = testbot.pop_message()
        assert "Current time in UTC: " in response
        assert "UTC+0000" in response

    def test_time_no_args(self, testbot):
        testbot.push_message("!time")
        assert "Am I supposed to guess the location?..." in testbot.pop_message()

    def test_time_extra_spaces(self, testbot):
        testbot.push_message("!time   new   york")
        assert "Current time in America/New_York: " in testbot.pop_message()

    def test_time_not_found(self, testbot):
        testbot.push_message("!time new errbot")
        assert "cannot find this city" in testbot.pop_message()
