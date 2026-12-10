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
    definition = module.get_function(function)
    function_type = definition.global_value_type
    parameters = function_type.get_function_parameters()
    if (definition.is_declaration or function_type.is_function_vararg
            or str(function_type.get_function_return()) != "i64"
            or len(parameters) != len(arguments)
            or any(str(parameter) != "i64" for parameter in parameters)):
        raise ValueError("JIT function signature must match the i64 arguments and result")
    target = native_target()
    module.triple = llvm.get_default_triple()
    module.data_layout = str(target.target_data)
    with llvm.create_mcjit_compiler(module, target) as engine:
        engine.finalize_object()
        address = engine.get_function_address(function)
        signature = ctypes.CFUNCTYPE(ctypes.c_int64, *([ctypes.c_int64] * len(arguments)))
        return signature(address)(*arguments)
