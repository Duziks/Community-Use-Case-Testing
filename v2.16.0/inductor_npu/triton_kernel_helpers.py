import torch
import torch_npu
from torch_npu.contrib import transfer_to_npu
from torch_npu.utils import _dynamo
_dynamo.use_jit_script = True
torch.cuda.get_device_capability = lambda :(10, 0)
import torch_npu.testing
import torch_npu._inductor

import triton
from triton.language import maximum as tl_maximum


@triton.constexpr_function
def transitive_constexpr_helper(x):
    return x + 1


@triton.jit
def maximum(a, b):
    return tl_maximum(a, b) + 100


@triton.jit
def transitive_jit_helper(x):
    return x + 1


@triton.jit
def transitive_triton_alias_kernel(a, b):
    return maximum(a, b)
