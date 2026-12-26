"""threat.py (Lab 1): a threat model of the marketplace's photo service, written as data so that a program can
check it.

The system. Sellers on a clothing marketplace upload photos of what they sell; the course's network files each photo
under one of ten categories. Each month the photos that staff have confirmed join the training data, and a training
job (which installs its Python packages from a package index) trains a new network and stores it in the model
registry, from which the service loads it. Partners may also classify images through a public API.

A threat model names what must be protected (assets), where an attacker can reach the system (entry points) and,
for each threat, its STRIDE category, how likely it is and how bad it would be (1 to 5 each), and the controls that
answer it.

    STRIDE                 the six categories of threat (Kohnfelder and Garg, 1999)                         (given)
    check(model)           the problems of a threat model, as a list of sentences (empty when it is complete)
    risk(threat)           likelihood times impact, 1 to 25
    ranked(model)          the threats by risk, highest first; equal risks in the order of their ids
    MODEL                  the threat model of the marketplace (completed in step 1.7)
"""

STRIDE = {
    "S": "Spoofing (pretending to be someone or something else)",
    "T": "Tampering (changing data, code or a model without the right to)",
    "R": "Repudiation (denying an action because nothing proves it)",
    "I": "Information disclosure (learning what one should not)",
    "D": "Denial of service (making the system unavailable or useless)",
    "E": "Elevation of privilege (gaining rights one should not have)",
}


def check(model):
    """model: a dict with "assets" (names), "entry_points" (names) and "threats" (dicts with keys id, stride,
    entry, asset, what, likelihood, impact, controls). The problems, in this order:
      - "threat T3: unknown entry point 'x'" and "... unknown asset 'x'" for names not in the model;
      - "threat T3: STRIDE letter must be one of STRIDE, not 'X'";
      - "threat T3: likelihood and impact must be whole numbers from 1 to 5";
      - "threat T3: no control" when its list of controls is empty;
      - "entry point 'x' has no threat" and then "asset 'x' has no threat", in the order of the model's lists.
    The problems of each threat come in the order of the threats."""
    # TODO 1.4: Checking a threat model
    raise NotImplementedError("TODO 1.4")


def risk(threat):
    # TODO 1.5: The risk of a threat
    raise NotImplementedError("TODO 1.5")


def ranked(model):
    # TODO 1.6: The threats ranked
    raise NotImplementedError("TODO 1.6")


def T(id, stride, entry, asset, what, likelihood, impact, controls):
    return dict(id=id, stride=stride, entry=entry, asset=asset, what=what, likelihood=likelihood, impact=impact,
                controls=controls)


MODEL = dict(
    assets=["model_weights", "training_data", "correct_categories", "service_uptime", "seller_photos"],
    entry_points=["public_api", "seller_upload", "training_store", "model_registry", "package_index"],
    threats=[
        T("T1", "T", "seller_upload", "correct_categories",
          "a seller alters a photo slightly so that it is filed under another category, where it reaches more "
          "buyers (evasion)",
          4, 3, ["staff review of new sellers' listings", "a robust model (Unit 2)"]),
        T("T2", "I", "public_api", "model_weights",
          "a competitor copies the network by querying the API and training on its answers (model stealing)",
          3, 3, ["answer with labels only", "a rate limit per partner", "watch for many similar queries"]),
        T("T3", "D", "public_api", "service_uptime",
          "a client floods the API so that partners' queries fail",
          3, 2, ["a rate limit per partner", "quotas"]),
        # TODO 1.7: The threat model completed
    ],
)
