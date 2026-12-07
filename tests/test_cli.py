from goldpath.cli import main


def test_list_shows_all_flavors(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "fastapi" in out
    assert "go" in out


def test_new_scaffolds_service(tmp_path, capsys):
    assert main(["new", "orders-api", "--flavor", "fastapi", "--output", str(tmp_path)]) == 0
    assert (tmp_path / "orders-api" / "app" / "main.py").is_file()
    assert "orders-api" in capsys.readouterr().out


def test_new_with_unknown_flavor_fails_cleanly(tmp_path, capsys):
    assert main(["new", "x", "--flavor", "rust", "--output", str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "unknown flavor" in err
    assert "fastapi, go" in err


def test_new_with_invalid_name_fails_cleanly(tmp_path, capsys):
    assert main(["new", "Bad Name", "--flavor", "go", "--output", str(tmp_path)]) == 1
    assert "invalid service name" in capsys.readouterr().err


def test_new_into_existing_dir_fails_cleanly(tmp_path, capsys):
    (tmp_path / "web").mkdir()
    assert main(["new", "web", "--flavor", "go", "--output", str(tmp_path)]) == 1
    assert "already exists" in capsys.readouterr().err


def test_new_defaults_to_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["new", "svc", "--flavor", "go"]) == 0
    assert (tmp_path / "svc" / "go.mod").is_file()


def test_new_includes_k8s_manifests_by_default(tmp_path):
    assert main(["new", "orders-api", "--flavor", "fastapi", "--output", str(tmp_path)]) == 0
    assert (tmp_path / "orders-api" / "k8s" / "deployment.yaml").is_file()
    assert (tmp_path / "orders-api" / "grafana" / "dashboard.json").is_file()


def test_new_with_no_k8s_skips_platform_assets(tmp_path):
    assert main(
        ["new", "orders-api", "--flavor", "fastapi", "--output", str(tmp_path), "--no-k8s"]
    ) == 0
    assert not (tmp_path / "orders-api" / "k8s").exists()
    assert not (tmp_path / "orders-api" / "grafana").exists()


def test_new_with_output_that_is_a_file_fails_cleanly(tmp_path, capsys):
    not_a_dir = tmp_path / "afile"
    not_a_dir.write_text("")
    assert main(["new", "web", "--flavor", "go", "--output", str(not_a_dir)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error: ")
    assert "Not a directory" in err


def test_new_with_nonexistent_output_fails_cleanly_without_creating_dirs(tmp_path, capsys):
    typo_output = tmp_path / "sevrices" / "nested" / "deep"
    assert main(["new", "web", "--flavor", "go", "--output", str(typo_output)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error: ")
    # A typo'd --output must not silently create a new directory tree.
    assert not typo_output.exists()
    assert not (tmp_path / "sevrices").exists()
