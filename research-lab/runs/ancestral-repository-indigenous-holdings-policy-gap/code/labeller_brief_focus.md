# G7 labeller brief: dataset focus (plan 2.3)

You are one of two independent labellers for a study of how research data repositories govern data about
Indigenous peoples. You will read short dataset descriptions (title, up to 400 words of description, subjects),
exactly as an automatic classifier saw them. You do not see which repository holds a dataset, any classifier output,
or the other labeller's work. Judge only from the packet. Do not look the datasets up anywhere else.

Each dataset is one file, `data/validation/focus/packets/F###.md`. Your batch file lists the ids to label.

Give each dataset one class:

- `focus`: the dataset's main subject is Indigenous peoples or communities (anywhere in the world), or their lands,
  territories, languages, knowledge, cultural heritage, health, education, governance or rights. Data collected with
  or by an Indigenous community, nation, tribe, iwi or organisation counts. Archaeological or ethnographic data
  about the ancestors or heritage of present-day Indigenous peoples counts. Data whose main subject is a place
  (e.g. a reserve, reservation, tribal land or Māori land) counts only if it is presented as Indigenous land.
  Who counts as Indigenous: peoples who identify or are recognised as Indigenous, for example Native Americans and
  Alaska Natives, First Nations, Inuit and Métis, Native Hawaiians, Māori and other Pacific Islander peoples in their
  homelands, Aboriginal and Torres Strait Islander peoples, Sámi, Indigenous peoples of Latin America, Adivasi and
  hill tribes, Ainu, Taiwanese Indigenous peoples, and African peoples such as the San, Batwa or Maasai. The general
  population of a country or former colony, or a large ethnic group within it, is not an Indigenous people for this
  study just because an old record calls them "natives" or "indigenous".
  Old photographs and documents from missions and colonies often call the local population "natives" or
  "indigenous", and catalogues often give them a subject heading such as "Indigenous populations" or "Indigenous
  peoples". That alone does not make a record `focus`: it needs to name a people that counts under this rule, or use
  a general modern term for Indigenous peoples (such as "Indigenous children in North America"). The general
  population of a country or former colony, or one of its large ethnic groups, is not an Indigenous people for this
  study unless the record presents it as one.
- `variable_only`: the dataset is about something else (e.g. a general population survey, a health register, a
  school census) but includes Indigenous people as a category or group, such as a race or ethnicity variable
  ("American Indian or Alaska Native", "Aboriginal and Torres Strait Islander", "Māori") or a subgroup analysis.
- `not`: no Indigenous peoples are involved. Examples: a taxonomic "tribe" of plants or animals; "native" species;
  "indigenous" meaning native or local (indigenous plants, animals, breeds, livestock, landraces or crop
  varieties, indigenous bacteria, indigenous technology, home-grown ("indigenised") science or methods); SAMI as an
  instrument or survey name; Cree, Hopi or similar as a personal name, a place or a software name; "tribal" in an
  unrelated sense.

When the text is too thin to tell, choose the class the text most supports. Do not guess from what a survey's name
suggests unless the description says it.

Write your labels to the file you are given, as tab-separated lines with a header:

```
id	class
F001	focus
F002	not
```

One line per id in your batches, no other columns. Then reply with only the number of lines written.
