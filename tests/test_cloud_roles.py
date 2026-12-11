import pytest
from inqaba import InqConfig


def test_roles_resolve_configured_provider(configured_test_cloud):
	provider, root = configured_test_cloud
	config = InqConfig.load()
	assert config.test_cloud == provider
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
	config = InqConfig({"Cloud": {k: f"/{k}" for k in "ABCD"}, "DefaultCloudOrder": ["A"], **roles})
	assert (config.live_data_cloud, config.live_media_cloud, config.test_data_cloud, config.test_media_cloud) == expected
	assert (config.live_cloud, config.test_cloud) == (expected[0], expected[2])


@pytest.mark.parametrize("key", ["LiveDataCloud", "LiveMediaCloud", "TestDataCloud", "TestMediaCloud", "LiveCloud"])
def test_invalid_role_names_the_key(key):
	with pytest.raises(ValueError, match=key):
		InqConfig({"Cloud": {}, key: "Missing"})


def test_missing_live_data_source_does_not_supply_a_test_role():
	config = InqConfig()
	assert config.test_data_cloud is None and config.test_media_cloud is None
	with pytest.raises(ValueError, match="DefaultCloudOrder"):
		_ = config.live_data_cloud
