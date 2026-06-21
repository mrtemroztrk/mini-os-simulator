"""
Test - File System ve Journaling (Modul 14-15)
"""

import unittest
from filesystem.fs_core import FileSystem, FileSystemError
from filesystem.journaling import Journal, JournaledFileSystem


class TestFileSystem(unittest.TestCase):

    def setUp(self):
        self.fs = FileSystem()

    def test_create_directory(self):
        node = self.fs.create_directory("/home")
        self.assertTrue(node.is_directory)
        self.assertEqual(node.name, "home")

    def test_create_nested_directory(self):
        self.fs.create_directory("/home")
        self.fs.create_directory("/home/user")
        node = self.fs.lookup("/home/user")
        self.assertTrue(node.is_directory)

    def test_create_file_with_content(self):
        self.fs.create_directory("/data")
        self.fs.create_file("/data/notes.txt", content="merhaba")
        node = self.fs.lookup("/data/notes.txt")
        self.assertFalse(node.is_directory)
        self.assertEqual(node.content, "merhaba")

    def test_delete_file(self):
        self.fs.create_directory("/data")
        self.fs.create_file("/data/temp.txt")
        self.fs.delete("/data/temp.txt")
        with self.assertRaises(FileSystemError):
            self.fs.lookup("/data/temp.txt")

    def test_delete_directory(self):
        self.fs.create_directory("/tmp")
        self.fs.delete("/tmp")
        with self.assertRaises(FileSystemError):
            self.fs.lookup("/tmp")

    def test_lookup_nonexistent_raises(self):
        with self.assertRaises(FileSystemError):
            self.fs.lookup("/nonexistent")

    def test_duplicate_name_raises(self):
        self.fs.create_directory("/home")
        with self.assertRaises(FileSystemError):
            self.fs.create_directory("/home")

    def test_create_file_in_nonexistent_dir_raises(self):
        with self.assertRaises(FileSystemError):
            self.fs.create_file("/missing_dir/file.txt")

    def test_print_tree_runs_without_error(self):
        self.fs.create_directory("/home")
        self.fs.create_directory("/home/user")
        self.fs.create_file("/home/user/a.txt")
        # print_tree cikti uretmeli, hata vermemeli
        self.fs.print_tree()


class TestJournal(unittest.TestCase):

    def test_begin_creates_pending_entry(self):
        journal = Journal()
        entry = journal.begin("CREATE_FILE", {"path": "/test.txt"})
        self.assertEqual(entry.status, "PENDING")

    def test_commit_changes_status(self):
        journal = Journal()
        entry = journal.begin("CREATE_FILE", {"path": "/test.txt"})
        journal.commit(entry)
        self.assertEqual(entry.status, "COMMITTED")

    def test_pending_entries_returns_uncommitted(self):
        journal = Journal()
        e1 = journal.begin("CREATE_FILE", {"path": "/a.txt"})
        e2 = journal.begin("CREATE_FILE", {"path": "/b.txt"})
        journal.commit(e1)
        pending = journal.pending_entries()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0].entry_id, e2.entry_id)


class TestJournaledFileSystem(unittest.TestCase):

    def setUp(self):
        self.fs = FileSystem()
        self.fs.create_directory("/data")
        self.jfs = JournaledFileSystem(self.fs)

    def test_normal_create_file(self):
        self.jfs.create_file_journaled("/data/ok.txt", content="test")
        node = self.fs.lookup("/data/ok.txt")
        self.assertEqual(node.content, "test")
        # Journal'daki kayit COMMITTED olmali
        self.assertEqual(self.jfs.journal.log[-1].status, "COMMITTED")

    def test_crash_simulation_leaves_pending(self):
        self.jfs.create_file_journaled(
            "/data/crash.txt", content="data", simulate_crash=True)
        pending = self.jfs.journal.pending_entries()
        self.assertEqual(len(pending), 1)
        # Dosya gercekte OLUSMAMIS olmali (crash yazmadan once oldu)
        with self.assertRaises(FileSystemError):
            self.fs.lookup("/data/crash.txt")

    def test_recover_rolls_back_pending(self):
        self.jfs.create_file_journaled(
            "/data/incomplete.txt", simulate_crash=True)
        rolled_back = self.jfs.recover()
        self.assertEqual(len(rolled_back), 1)
        self.assertEqual(rolled_back[0].status, "ROLLED_BACK")
        # Artik pending kalmamali
        self.assertEqual(len(self.jfs.journal.pending_entries()), 0)

    def test_recover_clean_system(self):
        self.jfs.create_file_journaled("/data/clean.txt")
        rolled_back = self.jfs.recover()
        self.assertEqual(len(rolled_back), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
