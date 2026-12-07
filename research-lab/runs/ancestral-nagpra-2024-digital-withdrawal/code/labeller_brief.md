# Labeller brief: which group of peoples made or is the subject of this museum object?

You will read short catalogue records of objects (title, culture, subject headings, places, department, collection,
and the start of a description). Each record is an object held by a US library, archive, historical society or
museum. For each record choose exactly one class. Judge only from the text given. Do not look anything up.

## Classes

The class list in your packet is shown in a fixed order; that order means nothing.

- **A, Native American / Alaska Native / Native Hawaiian (United States).** The object was made by, used by or
  attributed to a Native American people of the United States (including Alaska Native peoples such as Iñupiat,
  Yup'ik, Aleut/Unangan, Tlingit, Haida, Athabascan) or by Native Hawaiians. Peoples whose lands cross the US-Canada
  border (for example Blackfoot, Ojibwe/Anishinaabe, Mohawk/Haudenosaunee, Haida, Tlingit, Coast Salish) count as A
  unless the record places the object only in Canada. Archaeological objects of US peoples (Hohokam, Ancestral
  Puebloan, Mississippian, Hopewell and so on) are A. Generic US usage such as "Indian basket", "Indian beadwork",
  "Indians of North America" is A.
- **C, Canada only.** First Nations, Métis or Inuit objects that the record places only in Canada (for example a
  Kwakwaka'wakw mask from British Columbia, an Inuit carving from Nunavut).
- **B, Indigenous peoples of Oceania (not Hawaiʻi) or Latin America.** Objects made by Indigenous peoples of
  Oceania (Māori, Aboriginal Australian, Torres Strait Islander, Papua New Guinea, Solomon Islands, Vanuatu, Fiji,
  Samoa, Tonga, the Marquesas, Micronesia and so on), or of Mexico, Central America, the Caribbean or South America,
  including pre-Columbian objects (Maya, Aztec, Olmec, Inca, Moche, Taíno and so on).
- **O, other.** Everything else: objects not made by or about these peoples, including objects about Native peoples
  made by non-Native makers only as souvenirs or depictions *if* the record makes clear that the maker is not
  Native; objects from Africa, Asia or Europe; Indigenous peoples of Africa or Asia; colonial or modern Latin
  American objects with no Indigenous attribution; objects of India ("Indian" meaning South Asian); records where
  nothing indicates an Indigenous people at all.

## Rules for hard cases

- If the record names a US Native people or uses US "Indian" object language, choose A even if a Latin American
  place is also named (A takes precedence over B).
- A depiction of Native people (a figurine of an "Indian chief", a souvenir) made by an unnamed maker: choose A if
  it reads as a Native-made or Native-used object, O if the record says it was made by a non-Native maker or
  company.
- If the record is too thin to tell (for example only "Basket"), choose O.
- Do not guess from the holding institution or collection name alone unless it plainly says the collection is of
  Native American, Oceanian or pre-Columbian objects.

## Scope (a second, separate judgement)

For every item also say whether the record describes an **object**:
- **Y**: a made or used thing (a basket, pot, garment, tool, carving, painting, model and so on), or a photograph,
  scan or drawing *of such a thing*.
- **N**: anything else: a photograph of people, places, buildings or events; a document, letter, book, newspaper,
  map or sound recording; a natural-history specimen (a plant, an animal, a rock).

Judge scope from the text alone, as for the class. Scope and class are independent: an O record can be Y.

## Output

For every item, one line: the item id, a tab, the class letter (A, B, C or O), a tab, and the scope letter (Y or N).
Begin the file with the header line `item<TAB>class<TAB>scope`. Label every item in your packet, in any order.
