"""Check one customer's data against the allowed ranges of input_schema.json."""


def check_customer(customer, schema):
    """Return a dictionary {input name: problem}. It is empty when the customer's data is valid."""
    problems = {}
    for name, allowed in schema.items():
        if name not in customer:
            problems[name] = "missing"
            continue
        value = customer[name]
        # In Python, True and False are also whole numbers (1 and 0), so they are refused first.
        if isinstance(value, bool) or not isinstance(value, int):
            problems[name] = "must be a whole number"
        elif value < allowed["min"] or value > allowed["max"]:
            problems[name] = f"must be from {allowed['min']} to {allowed['max']}"
    return problems
