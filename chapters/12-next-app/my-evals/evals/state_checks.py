"""Read your app's data after each run. Trust the data,
not the reply. Add one check per action that changes
something; leave the list empty if nothing changes."""

def snapshot():
    return {}

STATE_CHECKS = [
    # ("refund landed", refund_landed),
]
