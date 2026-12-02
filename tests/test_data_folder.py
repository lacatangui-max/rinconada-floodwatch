from data.data_folder import get_data_dir, get_db_path


def test_data_dir_uses_env_and_is_created(tmp_path, monkeypatch):
    target = tmp_path / "store"
    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(target))
    assert get_data_dir() == target
    assert target.exists()


def test_db_path_lives_in_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(tmp_path))
    assert get_db_path() == tmp_path / "floodwatch.db"