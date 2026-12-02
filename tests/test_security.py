from viewmodels.security import hash_password, verify_password


def test_hash_roundtrip():
    salt, digest = hash_password("secret123")
    assert verify_password("secret123", salt, digest)


def test_wrong_password_fails():
    salt, digest = hash_password("secret123")
    assert not verify_password("wrong-pass", salt, digest)


def test_same_password_gets_different_salts():
    first = hash_password("secret123")
    second = hash_password("secret123")
    assert first[0] != second[0]
    assert first[1] != second[1]


def test_hash_is_not_the_password():
    _, digest = hash_password("secret123")
    assert "secret123" not in digest