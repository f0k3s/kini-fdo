import unittest
from todo import TaskManager

class TestTodoApp(unittest.TestCase):

    def setUp(self):
        # Create a fresh manager before each test
        self.tm = TaskManager()

    def test_add_task(self):
        # Test 1: Check if task is added correctly
        task = self.tm.add_task("Buy bread", priority="high")
        self.assertEqual(task["title"], "Buy bread")
        self.assertEqual(task["priority"], "high")
        self.assertFalse(task["done"])

    def test_add_empty_task(self):
        # Test 2: Check if empty task raises error
        with self.assertRaises(ValueError):
            self.tm.add_task("   ")

    def test_complete_task(self):
        # Test 3: Check if task can be marked as done
        task = self.tm.add_task("Wash dishes")
        result = self.tm.complete_task(task["id"])
        self.assertTrue(result)
        
        completed_tasks = self.tm.filter_tasks(done=True)
        self.assertEqual(len(completed_tasks), 1)

    def test_filter_tasks(self):
        # Test 4: Check priority filtering
        self.tm.add_task("Task 1", priority="low")
        self.tm.add_task("Task 2", priority="high")
        
        high_priority = self.tm.filter_tasks(priority="high")
        self.assertEqual(len(high_priority), 1)
        self.assertEqual(high_priority[0]["title"], "Task 2")

if __name__ == '__main__':
    unittest.main()