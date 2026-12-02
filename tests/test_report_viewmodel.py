FIELDS = {
    "location_name": "Nabua Poblacion",
    "latitude": "13.41",
    "longitude": "123.37",
    "water_level": "knee",
    "description": "Road is flooded near the market",
    "observed_at": "2026-12-01 10:00",
}


def switch_to(auth_vm, make_user, username, role="resident"):
    """Log out, create the account, and log in as it."""
    auth_vm.logout()
    password = make_user(username, role)
    assert auth_vm.login(username, password) is None


def test_submit_requires_login(report_vm):
    assert "_form" in report_vm.submit_report(**FIELDS)


def test_submit_saves_and_lists(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    assert report_vm.submit_report(**FIELDS) == {}
    assert len(report_vm.reports) == 1


def test_invalid_submit_saves_nothing(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    errors = report_vm.submit_report(**{**FIELDS, "latitude": "abc"})
    assert "latitude" in errors
    assert report_vm.reports == []


def test_owner_can_edit_report(report_vm, report_repo, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    errors = report_vm.edit_report(
        report_id, **{**FIELDS, "location_name": "Baao Centro"}
    )
    assert errors == {}
    assert report_repo.get(report_id)["location_name"] == "Baao Centro"


def test_residents_cannot_change_status(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    assert report_vm.change_status(report_id, "under_review") is not None
    assert report_vm.reports[0]["status"] == "submitted"


def test_staff_can_review_and_action_is_recorded(
    report_vm, report_repo, auth_vm, make_user
):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    switch_to(auth_vm, make_user, "maria_staff", "staff")
    assert report_vm.change_status(report_id, "under_review", "Checking") is None
    assert report_repo.get(report_id)["status"] == "under_review"
    assert len(report_repo.list_actions(report_id)) == 1


def test_invalid_transition_is_refused(report_vm, report_repo, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    switch_to(auth_vm, make_user, "maria_staff", "staff")
    assert report_vm.change_status(report_id, "verified") is not None
    assert report_repo.get(report_id)["status"] == "submitted"


def test_undo_restores_status_in_database(
    report_vm, report_repo, auth_vm, make_user
):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    switch_to(auth_vm, make_user, "maria_staff", "staff")
    report_vm.change_status(report_id, "under_review")
    assert report_vm.undo() is None
    assert report_repo.get(report_id)["status"] == "submitted"


def test_delete_then_undo(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    assert report_vm.delete_report(report_id) is None
    assert report_vm.reports == []
    assert report_vm.can_undo
    assert report_vm.undo() is None
    assert len(report_vm.reports) == 1


def test_cannot_delete_someone_elses_report(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    switch_to(auth_vm, make_user, "pedro_res")
    assert report_vm.delete_report(report_id) is not None
    assert len(report_vm.reports) == 1


def test_undo_with_nothing_to_undo(report_vm):
    assert report_vm.undo() == "Nothing to undo."


def test_undo_history_is_cleared_on_account_switch(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_vm.delete_report(report_vm.reports[0]["id"])
    switch_to(auth_vm, make_user, "pedro_res")
    assert report_vm.undo() == "Nothing to undo."


def test_derived_counts(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_vm.submit_report(**{**FIELDS, "water_level": "waist"})
    first_id = report_vm.reports[0]["id"]
    switch_to(auth_vm, make_user, "maria_staff", "staff")
    report_vm.change_status(first_id, "under_review")
    assert report_vm.total_reports == 2
    assert report_vm.count_by_status == {"submitted": 1, "under_review": 1}
    assert report_vm.count_by_water_level == {"knee": 1, "waist": 1}


def test_filters_narrow_and_clear(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_vm.submit_report(**{**FIELDS, "water_level": "waist"})
    report_vm.set_filter(water_level="waist")
    assert len(report_vm.reports) == 1
    report_vm.clear_filters()
    assert len(report_vm.reports) == 2


def test_listeners_are_notified_on_submit(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    calls = []
    report_vm.subscribe(lambda: calls.append(1))
    report_vm.submit_report(**FIELDS)
    assert len(calls) == 1


def test_allowed_next_statuses_depend_on_role(report_vm, auth_vm, make_user):
    switch_to(auth_vm, make_user, "juan_res")
    report_vm.submit_report(**FIELDS)
    report_id = report_vm.reports[0]["id"]
    assert report_vm.allowed_next_statuses(report_id) == []
    switch_to(auth_vm, make_user, "maria_staff", "staff")
    assert report_vm.allowed_next_statuses(report_id) == ["under_review", "rejected"]