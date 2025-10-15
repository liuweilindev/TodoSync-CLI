from todosync.core import TodoStore, Syncer, LOCAL_FILE, REMOTE_SNAPSHOT


def test_add_and_list(tmp_path, monkeypatch):
    monkeypatch.setattr("todsync.core.DATA_DIR", tmp_path)
    monkeypatch.setattr("todsync.core.LOCAL_FILE", tmp_path/"todos.json")
    monkeypatch.setattr("todsync.core.REMOTE_SNAPSHOT", tmp_path/"remote.json")

    s = TodoStore(LOCAL_FILE)
    tid = s.add("try test")
    assert tid == 1
    items = s.list()
    assert items and items[0]["text"] == "try test"


def test_sync_push_pull(tmp_path, monkeypatch):
    monkeypatch.setattr("todsync.core.DATA_DIR", tmp_path)
    monkeypatch.setattr("todsync.core.LOCAL_FILE", tmp_path/"todos.json")
    monkeypatch.setattr("todsync.core.REMOTE_SNAPSHOT", tmp_path/"remote.json")

    s = TodoStore(LOCAL_FILE)
    s.add("a")
    sy = Syncer.default()
    sy.push()
    # mutate remote directly
    REMOTE_SNAPSHOT.write_text('[{"id":1,"text":"a","done":true}]')
    sy.pull()
    items = s.list()
    assert items[0]["done"] is True
