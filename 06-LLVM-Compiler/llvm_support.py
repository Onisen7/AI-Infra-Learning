"""Small lab helpers for verified, self-authored LLVM IR on the native CPU."""

import ctypes

from llvmlite import binding as llvm


def verified_module(text: str):
    module = llvm.parse_assembly(text)
    module.verify()
    return module


def native_target():
    llvm.initialize_native_target()
    llvm.initialize_native_asmprinter()
    return llvm.Target.from_default_triple().create_target_machine()


def execute_i64(text: str, function: str, arguments: tuple[int, ...]) -> int:
    """Execute an i64 function whose parameter types are also all i64."""
    module = verified_module(text)
    target = native_target()
    module.triple = llvm.get_default_triple()
    module.data_layout = str(target.target_data)
    with llvm.create_mcjit_compiler(module, target) as engine:
        engine.finalize_object()
        address = engine.get_function_address(function)
        signature = ctypes.CFUNCTYPE(ctypes.c_int64, *([ctypes.c_int64] * len(arguments)))
        return signature(address)(*arguments)
