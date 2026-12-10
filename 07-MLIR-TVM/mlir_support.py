"""Validate course MLIR using the IREE distribution's real MLIR parser."""


def verify_mlir(text: str) -> str:
    from iree.compiler import ir

    with ir.Context():
        try:
            module = ir.Module.parse(text)
            if not module.operation.verify():
                raise ValueError("MLIR verification returned false")
            return str(module)
        except ir.MLIRError as error:
            raise ValueError(str(error)) from error
