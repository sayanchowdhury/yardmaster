from yardmaster.core.version import Version


def test_version_parse_three_part():
    v = Version.parse("1.2.3")
    assert (v.major, v.minor, v.patch, v.build) == (1, 2, 3, 0)
    assert str(v) == "1.2.3"


def test_version_parse_four_part():
    v = Version.parse("1.2.3.4")
    assert (v.major, v.minor, v.patch, v.build) == (1, 2, 3, 4)
    assert str(v) == "1.2.3.4"
