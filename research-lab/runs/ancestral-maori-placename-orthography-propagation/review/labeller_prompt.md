# G7 match audit: labeller brief

You are one of two independent labellers. You see pairs of records and judge one thing for each: **do the NZ
Gazetteer record and the OpenStreetMap (OSM) element describe the same real-world feature?** You do not see the
other labeller's answers, and you are not told which pairs the matcher accepted.

Each pair gives:
- the Gazetteer name, its feature type (e.g. Stream, Hill, Locality) and its coordinate (latitude, longitude);
- the OSM element's type and id, its `name` tag, its class tags (e.g. `waterway=stream`, `natural=peak`,
  `place=locality`) and the shortest distance in km from the Gazetteer coordinate to the element's geometry.

**Rule.** Answer `same` if the two plausibly describe the same feature: the names agree once spelling marks
(macrons, double vowels, case, hyphens, spaces) are ignored, the kinds of feature are compatible (a stream and a
waterway, a hill and a peak, a locality and a place), and the distance fits the kind of feature. A long river or a
range can be several km from a single Gazetteer point. A point feature such as a hill, a rock or a pā site should be
close. Answer `different` if the kinds are incompatible (a stream and a road named after it, a hill and a school), or
the distance is too large for that kind of feature, or the names differ in more than spelling marks. Answer `unsure`
only when the record genuinely cannot decide it.

You may open the public OSM page of an element (https://www.openstreetmap.org/<type>/<id>) or the Gazetteer page
(https://gazetteer.linz.govt.nz/place/<name_id>) to check, read-only. Make no edits anywhere, and contact no one.

Return one line per pair, `pair_id<TAB>same|different|unsure<TAB>short reason`, and nothing else.
