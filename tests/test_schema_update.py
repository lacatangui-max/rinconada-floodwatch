from data.advisory_repository import AdvisoryRepository
from data.settings_repository import SettingsRepository
from viewmodels.advisory_viewmodel import AdvisoryViewModel
from viewmodels.user_admin_viewmodel import UserAdminViewModel

PROFILE = {"full_name": "Juan Test", "municipality": "Bula", "barangay": "Sample"}


def login_as(auth_vm, make_user, name, role):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None


def test_register_with_profile_saves_fields(auth_vm, user_repo):
    assert auth_vm.register("juan@example.com", "password123", PROFILE) == {}
    row = user_repo.get_by_username("juan@example.com")
    assert row["municipality"] == "Bula"
    assert row["is_active"] == 1


def test_register_rejects_bad_contact(auth_vm):
    errors = auth_vm.register("not a contact", "password123", PROFILE)
    assert "username" in errors


def test_deactivated_account_cannot_log_in(auth_vm, user_repo, make_user):
    password = make_user("maria", "resident")
    user_repo.set_active(user_repo.get_by_username("maria")["id"], False)
    assert "deactivated" in auth_vm.login("maria", password)


def test_filter_by_municipality(report_repo, user_id):
    args = (user_id, "Spot", 13.4, 123.4, "2026-12-01 08:00", "knee", "Water on road")
    report_repo.add(*args, municipality="Bula", barangay="A")
    report_repo.add(*args, municipality="Nabua", barangay="B")
    assert len(report_repo.search(municipality="Bula")) == 1
    assert len(report_repo.search()) == 2


def test_future_observation_time_is_rejected(auth_vm, report_vm, make_user):
    login_as(auth_vm, make_user, "juan_res", "resident")
    errors = report_vm.submit_report(
        "Spot", 13.4, 123.4, "knee", "Water on the road", "2999-01-01 08:00"
    )
    assert "observed_at" in errors


def test_staff_can_post_advisory_but_resident_cannot(
    conn, auth_vm, make_user, user_repo
):
    vm = AdvisoryViewModel(AdvisoryRepository(conn), auth_vm)
    login_as(auth_vm, make_user, "res1", "resident")
    assert "_form" in vm.post("Title", "Message", "Bula")
    auth_vm.logout()
    login_as(auth_vm, make_user, "staff1", "staff")
    assert vm.post("Title", "Message", "Bula") == {}
    assert vm.latest_for("Bula")["title"] == "Title"
    assert vm.latest_for("Nabua") is None


def test_all_municipalities_advisory_reaches_everyone(conn, auth_vm, make_user):
    vm = AdvisoryViewModel(AdvisoryRepository(conn), auth_vm)
    login_as(auth_vm, make_user, "admin1", "admin")
    vm.post("Everyone", "Message", "All municipalities")
    assert vm.latest_for("Baao") is not None
    assert vm.live_count == 1


def test_admin_cannot_change_own_role(auth_vm, user_repo, make_user):
    admin_vm = UserAdminViewModel(user_repo, auth_vm)
    login_as(auth_vm, make_user, "admin1", "admin")
    own_id = auth_vm.current_user["id"]
    assert admin_vm.set_role(own_id, "resident") is not None


def test_admin_can_deactivate_another_user_but_resident_cannot(
    auth_vm, user_repo, make_user
):
    admin_vm = UserAdminViewModel(user_repo, auth_vm)
    make_user("target", "resident")
    target_id = user_repo.get_by_username("target")["id"]
    login_as(auth_vm, make_user, "res1", "resident")
    assert admin_vm.set_active(target_id, False) is not None
    auth_vm.logout()
    login_as(auth_vm, make_user, "admin1", "admin")
    assert admin_vm.set_active(target_id, False) is None
    assert user_repo.get(target_id)["is_active"] == 0


def test_settings_round_trip(conn):
    settings = SettingsRepository(conn)
    assert settings.get("1:dark_mode", "off") == "off"
    settings.set("1:dark_mode", "on")
    settings.set("1:dark_mode", "off")
    assert settings.get("1:dark_mode") == "off"

def test_submit_saves_municipality_and_filters_by_it(
    auth_vm, report_vm, make_user
):
    login_as(auth_vm, make_user, "juan_res", "resident")
    errors = report_vm.submit_report(
        "Spot",
        13.4,
        123.4,
        "knee",
        "Water on the road",
        "2026-12-01 08:00",
        municipality="Bula",
        barangay="Sample",
    )
    assert errors == {}
    report_vm.set_filter(municipality="Bula")
    assert len(report_vm.reports) == 1
    report_vm.set_filter(municipality="Nabua")
    assert report_vm.reports == []