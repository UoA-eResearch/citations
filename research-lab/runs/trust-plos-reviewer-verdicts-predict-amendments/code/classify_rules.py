"""Candidate classifier (b): keyword rules for correction notices (plan.md section 0). Standard library only."""
import re

DATA = r"(data|dataset|value|values|result|results|conclusion|conclusions|statistic|statistical|p[- ]?value|odds ratio|" \
       r"hazard ratio|confidence interval|mean|median|percentage|sample size|calculation|analysis|analyses|estimate|" \
       r"measurement|units?|numbers?|axis|axes|scale bar|western blot|blot|band|panel|panels|image|images)"
OBJ = r"(fig\.?|figure|figures|table|tables|panel|panels|blot|blots|image|images|graph|chart|s\d+ (?:data|dataset|file|table|fig))"
ERR = r"(incorrect|error|errors|erroneous|wrong|mistake|duplicat\w*|reused|re-used|miscalculat\w*|mislabel\w*|" \
      r"should read|should be|was reported as|were reported as|replace\w*|revised|corrected|updated)"
MINOR = r"(funding|grant|affiliation|author name|author's name|authors' names|surname|initial|order of (?:the )?authors|" \
        r"author contributions?|contributions section|competing interests?|conflict of interest|acknowledg\w*|" \
        r"ethics statement|consent|data availability|reference|references|citation|cited|spelling|typograph\w*|" \
        r"orcid|e-?mail|corresponding author|keywords?|title of the article|article title|resolution|quality|" \
        r"legend|caption|formatting|file name|missing (?:from|in) the supporting)"
COSMETIC = r"(low[- ]resolution|image quality|resolution|legend|caption|formatting|label(?:s|ling)? (?:wording|text))"


def classify(title, body):
    t = f"{title} {body}".lower()
    sub = bool(re.search(OBJ + r"[^.]{0,120}?" + ERR, t) or re.search(ERR + r"[^.]{0,120}?" + OBJ, t)
               or re.search(DATA + r"[^.]{0,80}?" + ERR, t) or re.search(ERR + r"[^.]{0,80}?" + DATA, t))
    if sub and re.search(COSMETIC, t) and not re.search(DATA + r"[^.]{0,80}?(incorrect|error|wrong|duplicat)", t):
        sub = False
    if sub:
        return "substantive"
    if re.search(MINOR, t):
        return "minor"
    return "unclear"
