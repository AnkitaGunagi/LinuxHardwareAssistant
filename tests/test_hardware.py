
import unittest

from app.hardware import (
    parse_cpu_info,
    parse_memory_info,
    parse_storage_info,
    parse_gpu_info,
)


class TestHardwareParsers(unittest.TestCase):

    def test_cpu_info(self):
        output = """
Architecture: x86_64
CPU(s): 8
Model name: Intel Core i5
"""
        result = parse_cpu_info(output)

        self.assertEqual(result["architecture"], "x86_64")
        self.assertEqual(result["cpu_cores"], "8")
        self.assertEqual(result["processor"], "Intel Core i5")

    def test_memory_info(self):
        output = """
Mem: 16777216000 4000000000 12000000000
"""
        result = parse_memory_info(output)

        self.assertAlmostEqual(result["total_gb"], 15.63, places=1)
        self.assertAlmostEqual(result["used_gb"], 3.73, places=1)

    def test_storage_info(self):
        output = """
{
    "blockdevices": [
        {
            "name": "nvme0n1",
            "size": "512G",
            "type": "disk",
            "tran": "nvme"
        }
    ]
}
"""
        result = parse_storage_info(output)

        self.assertEqual(
            result["devices"][0]["name"],
            "nvme0n1"
        )

    def test_gpu_info(self):
        output = """
00:02.0 VGA compatible controller: Intel Corporation Integrated Graphics
"""
        result = parse_gpu_info(output)

        self.assertIn(
            "Intel Corporation Integrated Graphics",
            result["gpu"]
        )


if __name__ == "__main__":
    unittest.main()
