import pytest
from inqaba import InqConfig
from inqaba.config import _resolve_roles


def test_roles_resolve_configured_provider(configured_test_cloud):
	provider, root = configured_test_cloud
	config = InqConfig.load()
	assert config.test_cloud == config.test_data_cloud == provider
	assert config.live_cloud == config.live_data_cloud
	assert config.cloud_root(provider).as_path() == root
	with pytest.raises(ValueError, match="not configured"):
		config.cloud_root("Missing-" + provider)


def test_default_cloud_follows_available_configured_order(configured_test_cloud):
	config = InqConfig.load()
	expected = next((config.clouds[name] for name in config.default_cloud_order
		if name in config.clouds and config.clouds[name].is_dir()), None)
	assert config.get_cloud_root() == expected


@pytest.mark.parametrize(("roles", "expected"), [
	({"LiveDataCloud": "A", "LiveMediaCloud": "B", "TestDataCloud": "C", "TestMediaCloud": "D",
		"LiveCloud": "Unmapped", "TestCloud": 42}, ("A", "B", "C", "D")),
	({"LiveCloud": "B", "TestCloud": "D"}, ("B", None, None, None)),
	({}, ("A", None, None, None)),
])
def test_four_roles_resolve_independently(roles, expected):
	assert _resolve_roles(roles, set("ABCD"), "A") == expected


@pytest.mark.parametrize("key", ["LiveDataCloud", "LiveMediaCloud", "TestDataCloud", "TestMediaCloud", "LiveCloud"])
def test_invalid_role_names_the_key(key):
	with pytest.raises(ValueError, match=key):
		_resolve_roles({key: "Missing"}, set(), None)


def test_missing_live_data_source_does_not_supply_a_test_role():
	config = InqConfig()
	assert config.test_data_cloud is None and config.test_media_cloud is None
	with pytest.raises(ValueError, match="DefaultCloudOrder"):
		_ = config.live_data_cloud
