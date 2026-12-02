from app_info import APP_NAME, APP_VERSION


def test_app_info_has_name_and_version():
    assert APP_NAME == "Rinconada FloodWatch"
    assert APP_VERSION.count(".") == 2