
import unittest

from app.tools import execute_system_tool


class TestToolSecurity(unittest.TestCase):

    def test_unknown_tool_is_rejected(self):
        with self.assertRaises(ValueError):
            execute_system_tool("delete_all_files")

    def test_approved_cpu_tool_works(self):
        result = execute_system_tool("get_cpu_info")
        self.assertIsInstance(result, str)
        self.assertIn("Architecture", result)


if __name__ == "__main__":
    unittest.main()
