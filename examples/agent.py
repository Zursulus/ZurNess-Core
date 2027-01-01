"""A local agent asks for a report. Its supervisor checks a separate receipt."""
from zurness_core import decide


def review(request, receipt):
    """Only pass a fresh read from a trusted store. None means unknown."""
    return decide(dict(
        target="report", request=request, owner="writer",
        observed_target=receipt.get("target") if receipt is not None else None,
        observed_request=receipt.get("request") if receipt is not None else None,
        fresh=receipt is not None, verified=receipt is not None,
        effect=receipt.get("written") if receipt is not None else None,
        complete=receipt is not None and receipt.get("validated") is True,
        failures=0, events=[],
    ))


def run(write_report, read_receipt, request):
    # The worker's return value is a claim. Only the store can confirm it.
    write_report(request)
    return review(request, read_receipt(request))


if __name__ == "__main__":
    store = {}

    def writer(request):
        store[request] = dict(target="report", request=request,
                              written=True, validated=True)
        return "done"

    for tool in (lambda request: "done", writer):
        decision = run(tool, store.get, "r1")
        print(decision["action"], decision["reason"])
