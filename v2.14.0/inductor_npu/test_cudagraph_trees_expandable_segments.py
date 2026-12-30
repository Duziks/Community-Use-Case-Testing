import torch
import torch_npu
from torch_npu.contrib import transfer_to_npu
from torch_npu.utils import _dynamo
_dynamo.use_jit_script = True
torch.cuda.get_device_capability = lambda :(10, 0)
import torch_npu.testing
import torch_npu._inductor

# Owner(s): ["module: cuda"]
# run time cuda tests, but with the allocator using expandable segments

import os
import pathlib
import sys

import torch
from torch.testing._internal.common_cuda import IS_JETSON, IS_WINDOWS
from torch.testing._internal.common_utils import run_tests


pytorch_test_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.append(pytorch_test_dir)

HAS_NPU_AND_TRITON = torch.npu.is_available() and _dynamo.has_triton()
if HAS_NPU_AND_TRITON:
    if __package__:
        from . import test_cudagraph_trees as tree_tests
    else:
        import test_cudagraph_trees as tree_tests

    class CudaGraphTreeTests(tree_tests.CudaGraphTreeTests):
        @classmethod
        def setUpClass(cls):
            super().setUpClass()
            allocator = torch.npu.memory
            if not allocator._snapshot()["allocator_settings"]["expandable_segments"]:
                allocator._set_allocator_settings("expandable_segments:True")
                cls.addClassCleanup(
                    allocator._set_allocator_settings, "expandable_segments:False"
                )


if __name__ == "__main__" and HAS_NPU_AND_TRITON and not IS_JETSON and not IS_WINDOWS:
    REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
    if (REPO_ROOT / "tools/stats/import_test_stats.py").is_file():
        sys.path.insert(0, str(REPO_ROOT))
        try:
            from tools.stats.import_test_stats import get_disabled_tests
        finally:
            sys.path.remove(str(REPO_ROOT))

        get_disabled_tests(".")

    run_tests()
