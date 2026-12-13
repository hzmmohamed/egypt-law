// The narration, shot by shot: what the voice says (English, numbers spelled as spoken) and the
// Arabic caption shown with it. From script/script.md and storyboard/storyboard.md; facts in
// research/facts.md. `after` is the pause once the line is said.

export interface Line {
  readonly say: string
  readonly caption: string
  readonly after?: `${number} seconds`
}

export const lines: ReadonlyArray<ReadonlyArray<Line>> = [
  // S01
  [{ say: "This sentence wasn't born in Egypt.", caption: "هذه الجملة ليست مصريةَ المولد.", after: "0.5 seconds" }],
  // S02
  [
    { say: "It was born in Belgium, in eighteen thirty-one:", caption: "وُلدت في بلجيكا، سنة ١٨٣١:" },
    { say: "All powers emanate from the nation.", caption: "«كل السلطات مصدرها الأمة».", after: "0.6 seconds" },
  ],
  // S03
  [
    { say: "In nineteen twenty-three it reached Cairo,", caption: "سنة ١٩٢٣ وصلت إلى القاهرة،" },
    { say: "and was translated sentence for sentence: Article twenty-three.", caption: "وتُرجمت جملةً بجملة: المادة ٢٣." },
  ],
  // S04
  [
    { say: "Even its tail came along: in the manner this constitution sets out.", caption: "حتى ذيلُها جاء معها: «على الوجه المبين بهذا الدستور»." },
    { say: "In the drawer: codes a French lawyer wrote back in eighteen seventy-five.", caption: "في الدُّرج، قوانين كتبها محامٍ فرنسي منذ ١٨٧٥." },
    { say: "The constitution, though, leaned Belgian.", caption: "أما الدستور… فبلجيكيّ الهوى.", after: "0.6 seconds" },
  ],
  // S05
  [{ say: "Its colleagues: the word King, forty-nine times.", caption: "زملاؤها في المكتب: كلمة «الملك»، ٤٩ مرة.", after: "0.5 seconds" }],
  // S06
  [{ say: "In nineteen thirty a new constitution came, and took a hundred and eighteen articles from the old one, almost word for word.", caption: "سنة ١٩٣٠ جاء دستور جديد، ونقل عن القديم ١١٨ مادة تكاد تكون حرفية." }],
  // S07
  [
    { say: "Then it was ended.", caption: "ثم أُلغي." },
    { say: "Three hundred and seventy-seven days with no constitution.", caption: "٣٧٧ يومًا بلا دستور.", after: "0.4 seconds" },
  ],
  // S08
  [{ say: "Then the old one came back out of the drawer.", caption: "ثم أُخرج القديم من الدُّرج.", after: "0.4 seconds" }],
  // S09
  [
    { say: "Nineteen fifty-two: the constitution fell.", caption: "١٩٥٢: سقط الدستور." },
    { say: "Three and a half years in the dark.", caption: "ثلاث سنوات ونصف في الظلام.", after: "0.6 seconds" },
  ],
  // S10
  [
    { say: "When the light came back in fifty-six, King had shrunk from forty-nine to one.", caption: "وحين عاد الضوء سنة ١٩٥٦، كانت «الملك» قد تقلّصت من ٤٩ إلى واحدة." },
    { say: "Our sentence was reworded: sovereignty belongs to the nation.", caption: "وأُعيدت صياغة جملتنا: «السيادة للأمة»." },
    { say: "And the tail? Still there.", caption: "والذيل؟ باقٍ.", after: "0.5 seconds" },
  ],
  // S11
  [{ say: "Nineteen sixty-four: the nation was struck out, the people written in.", caption: "١٩٦٤: شُطبت «الأمة»، وكُتب «الشعب».", after: "0.3 seconds" }],
  // S12
  [
    { say: "Nineteen seventy-one: one word was added.", caption: "١٩٧١: أُضيفت كلمة واحدة." },
    { say: "Sovereignty belongs to the people… alone.", caption: "«السيادة للشعب… وحده».", after: "0.6 seconds" },
  ],
  // S13
  [
    { say: "Two desks over, Article seventy-seven: the presidential term is six years,", caption: "وعلى بُعد مكتبين، المادة ٧٧: مدة الرئاسة ست سنوات،" },
    { say: "and re-election is allowed for one further, consecutive term.", caption: "ويجوز إعادة الانتخاب «لمدة تالية ومتصلة»." },
    { say: "Once.", caption: "مرة واحدة.", after: "0.6 seconds" },
  ],
  // S14
  [
    { say: "In nineteen eighty, three words became two: for further terms…", caption: "سنة ١٩٨٠، صارت ثلاث كلمات كلمتين: «لمدد أخرى»…" },
    { say: "and the limit was gone.", caption: "واختفى الحد.", after: "1 seconds" },
  ],
  // S15
  [
    { say: "In the same referendum, Article two gained two letters: al.", caption: "وفي الاستفتاء نفسه، أُضيف إلى المادة الثانية حرفان: «ال»." },
    { say: "The principles of sharia were no longer a principal source, but the principal source.", caption: "لم تعد مبادئ الشريعة «مصدرًا رئيسيًا»، بل «المصدر الرئيسي».", after: "0.5 seconds" },
  ],
  // S16
  [{ say: "Then nothing changed… for twenty-five years.", caption: "ثم لم يتغير شيء… خمسًا وعشرين سنة.", after: "1.2 seconds" }],
  // S17
  [
    { say: "Twenty eleven: dark again.", caption: "٢٠١١: الظلام مرة أخرى." },
    { say: "The twenty twelve constitution lived a hundred and ninety days.", caption: "دستور ٢٠١٢ عاش ١٩٠ يومًا." },
    { say: "Then dark.", caption: "ثم الظلام.", after: "0.6 seconds" },
  ],
  // S18
  [{ say: "The twenty fourteen constitution took fifty-eight articles from its short-lived predecessor,", caption: "دستور ٢٠١٤ نقل ٥٨ مادة عن سلفه قصير العمر،" }],
  // S19
  [
    { say: "and brought the limit back: four years, renewable once.", caption: "وأعاد الحد: أربع سنوات، تتجدد مرة واحدة." },
    { say: "Twenty nineteen: six years, and two consecutive terms.", caption: "٢٠١٩: ست سنوات، ومدتان متتاليتان.", after: "0.8 seconds" },
  ],
  // S20
  [{ say: "Days with no constitution in force, in all: two thousand, five hundred and forty-eight.", caption: "مجموع الأيام بلا دستور: ٢٥٤٨ يومًا.", after: "0.8 seconds" }],
  // S21
  [
    { say: "As for our sentence, it's still at its desk, saying where power comes from…", caption: "أما جملتنا، فما زالت في مكتبها، تقول من أين تأتي السلطات…" },
    { say: "in the manner the constitution sets out.", caption: "«على الوجه المبين في الدستور».", after: "1.5 seconds" },
  ],
]
