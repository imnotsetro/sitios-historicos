from calculator.src import operations


def calculate(operation, a, b):
    if operation == "add":
        return operations.add(a, b)
    elif operation == "subtract":
        return operations.subtract(a, b)
    elif operation == "multiply":
        return operations.multiply(a, b)
    elif operation == "divide":
        return operations.divide(a, b)
    else:
        return "Invalid operation"