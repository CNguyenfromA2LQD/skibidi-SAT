"""
NGÂN HÀNG LUYỆN TẬP (Practice) — tách riêng khỏi đề thi.

Cấu trúc:
  SAT   -> chủ đề (topic) -> { đề luyện tập (lấy từ các đề mode="review" có sẵn),
                               bài tập kỹ năng (drills), bài đọc nâng cao (articles) }
  IELTS -> kỹ năng (skill)  -> bài tập; + bài đọc học thuật (articles)

Các loại item trong một bài tập / cuối bài đọc:
  choice : trắc nghiệm. SAT dùng "A. ..." (tự xáo trộn); IELTS dùng TRUE/FALSE/NOT GIVEN hoặc danh sách heading.
  gap    : điền từ, so khớp với danh sách đáp án chấp nhận (accept).
  open   : câu tự luận -> AI nhận xét. kind = short | opinion | ielts_task2 | ielts_task1 | paraphrase

Muốn thêm bài: thêm 1 dict vào danh sách tương ứng. Bài đọc AI tạo ra có thể "Tải JSON" trên web
rồi dán vào api/practice_articles.json để lưu vĩnh viễn (vì DB trên Vercel bị xóa khi cold-start).
"""
import json
import os
import random
import re
from typing import Any, Dict, List, Optional

SHUFFLE_SALT = "p1"
LETTERS = "ABCD"


# ------------------------------------------------------------------ helpers
def choice(iid: str, prompt: str, options: List[str], answer: str, explanation: str = "",
           notes: Optional[Dict[str, str]] = None, passage: str = "", table: Optional[Dict[str, Any]] = None,
           skill: str = "") -> Dict[str, Any]:
    item = {"id": iid, "type": "choice", "prompt": prompt, "options": options, "answer": answer,
            "explanation": explanation, "option_notes": notes or {}}
    if passage:
        item["passage"] = passage
    if table:
        item["table"] = table
    if skill:
        item["skill"] = skill
    return item


def gap(iid: str, prompt: str, accept: List[str], explanation: str = "") -> Dict[str, Any]:
    return {"id": iid, "type": "gap", "prompt": prompt, "accept": accept, "explanation": explanation}


def open_q(iid: str, prompt: str, kind: str = "short", min_words: int = 0, sample: str = "",
           context: str = "") -> Dict[str, Any]:
    item = {"id": iid, "type": "open", "prompt": prompt, "kind": kind, "min_words": min_words}
    if sample:
        item["sample"] = sample
    if context:
        item["context"] = context
    return item


TFNG = ["TRUE", "FALSE", "NOT GIVEN"]


def finalize_item(item: Dict[str, Any], shuffle: bool = True) -> Dict[str, Any]:
    """Chuẩn hoá item 'choice': tính answer_index + notes theo vị trí; xáo trộn phương án A–D."""
    if item.get("type") != "choice" or "answer_index" in item:  # đã chuẩn hoá rồi (VD: bài đọc AI đã lưu)
        return item
    opts = [str(o) for o in item.get("options", [])]
    lettered = len(opts) <= 4 and all(re.match(r"^[A-D][.)]\s", o) for o in opts)
    raw_notes = item.get("option_notes") or {}
    ans = str(item.get("answer", "")).strip()
    if lettered:
        texts = [re.sub(r"^[A-D][.)]\s*", "", o) for o in opts]
        ans_idx = LETTERS.index(ans[:1].upper()) if ans[:1].upper() in LETTERS[:len(texts)] else 0
        notes = [str(raw_notes.get(LETTERS[i], "")) for i in range(len(texts))]
        order = list(range(len(texts)))
        if shuffle:
            random.Random(str(item["id"]) + SHUFFLE_SALT).shuffle(order)
        item["options"] = [f"{LETTERS[i]}. {texts[o]}" for i, o in enumerate(order)]
        item["notes"] = [notes[o] for o in order]
        item["answer_index"] = order.index(ans_idx)
    else:
        norm = [o.strip().lower() for o in opts]
        item["answer_index"] = norm.index(ans.lower()) if ans.lower() in norm else 0
        item["notes"] = [str(raw_notes.get(o, "")) for o in opts]
    item.pop("option_notes", None)
    item.pop("answer", None)
    return item


def finalize_items(items: List[Dict[str, Any]], shuffle: bool = True) -> List[Dict[str, Any]]:
    return [finalize_item(dict(i), shuffle) for i in items]


# =============================================================================
# SAT — CHỦ ĐỀ
# =============================================================================
SAT_TOPICS: List[Dict[str, Any]] = [
    {"id": "science", "icon": "🔬", "name_vi": "Khoa học tự nhiên", "name_en": "Natural Science",
     "review_keyword": "Natural Science",
     "desc_vi": "Sinh học, sinh thái, thiên văn, địa chất — đọc giả thuyết, thí nghiệm và số liệu."},
    {"id": "literature", "icon": "📖", "name_vi": "Văn học", "name_en": "Literature",
     "review_keyword": "Literature",
     "desc_vi": "Văn xuôi, thơ, phê bình — suy luận nhân vật, giọng văn, chức năng câu."},
    {"id": "economics", "icon": "📈", "name_vi": "Kinh tế", "name_en": "Economics",
     "review_keyword": "Economics",
     "desc_vi": "Cung cầu, lạm phát, chính sách — đọc bảng số liệu và lập luận nhân quả."},
    {"id": "history", "icon": "🏛️", "name_vi": "Lịch sử & Công dân", "name_en": "US History and Civics",
     "review_keyword": "History & Civics",
     "desc_vi": "Văn kiện lập quốc, Tòa án Tối cao, quyền bầu cử, dân quyền — đọc lập luận lịch sử."},
    {"id": "arts", "icon": "🎨", "name_vi": "Nghệ thuật & Nhân văn", "name_en": "Humanities and the Arts",
     "review_keyword": "Humanities & Arts",
     "desc_vi": "Hội họa, kiến trúc, âm nhạc, múa, bảo tàng — phân tích tác phẩm và tranh luận văn hóa."},
    {"id": "psychology", "icon": "🧠", "name_vi": "Tâm lý & Khoa học xã hội", "name_en": "Psychology and Social Science",
     "review_keyword": "Psychology & Social Science",
     "desc_vi": "Thí nghiệm tâm lý, xã hội học, ngôn ngữ học — đọc thiết kế nghiên cứu và giới hạn của kết luận."},
]

SAT_EXERCISES: List[Dict[str, Any]] = [
    # ---------------------------------------------------------------- SCIENCE
    {
        "id": "sat_sci_wic", "exam": "SAT", "topic": "science", "skill": "Words in Context",
        "title": "Words in Context — từ vựng trong văn bản khoa học", "level": "Medium",
        "instructions": "Chọn từ chính xác và logic nhất. Mẹo: tự điền một từ của bạn trước khi xem đáp án.",
        "items": [
            choice("ssw1", "Which choice completes the text with the most logical and precise word?",
                   ["A. inconclusive", "B. definitive", "C. redundant", "D. unprecedented"], "A",
                   "Các thiết bị báo cáo số liệu mâu thuẫn và nhà khoa học không xác định được số liệu nào đáng tin → kết quả 'chưa đi đến kết luận'.",
                   {"A": "✓ inconclusive = chưa đủ để kết luận.", "B": "definitive = dứt khoát — ngược với 'conflicting'.",
                    "C": "redundant = thừa, lặp lại — không giải thích được sự mâu thuẫn.", "D": "unprecedented = chưa từng có — không liên quan."},
                   passage="Early measurements of the comet's composition were ______: different instruments aboard the spacecraft reported conflicting proportions of water and carbon dioxide, and researchers could not determine which readings were reliable."),
            choice("ssw2", "Which choice completes the text with the most logical and precise word?",
                   ["A. fleeting", "B. durable", "C. deliberate", "D. measurable"], "A",
                   "'Although… performed well' + 'warned' → lợi thế có thể KHÔNG kéo dài khi gặp điều kiện thực tế.",
                   {"A": "✓ fleeting = thoáng qua, ngắn ngủi.", "B": "durable = bền — ngược với lời cảnh báo.",
                    "C": "deliberate = có chủ ý — sai nghĩa.", "D": "measurable = đo được — không thể hiện sự lo ngại."},
                   passage="Although the new battery design performed well in laboratory tests, engineers warned that its advantages might prove ______ once the cells were exposed to the temperature swings of real-world use."),
            choice("ssw3", "Which choice completes the text with the most logical and precise word?",
                   ["A. undermined", "B. reinforced", "C. illustrated", "D. anticipated"], "A",
                   "Giả định phổ biến: chó sói đồng cỏ đô thị sống nhờ rác. Kết quả: phần lớn thức ăn là thức ăn tự nhiên → nghiên cứu làm LUNG LAY giả định.",
                   {"A": "✓ undermine = làm suy yếu (một giả định).", "B": "reinforce = củng cố — ngược.",
                    "C": "illustrate = minh hoạ — kết quả không minh hoạ giả định.", "D": "anticipate = dự đoán trước — không hợp."},
                   passage="A study of coyotes living in a large city ______ the common assumption that the animals depend on garbage for food: analysis of their diets showed that most of what they ate consisted of rodents, fruit, and other natural foods."),
            choice("ssw4", "Which choice completes the text with the most logical and precise word?",
                   ["A. inaccessible", "B. abundant", "C. fragile", "D. conspicuous"], "A",
                   "Phải dùng robot điều khiển từ xa chịu được áp suất và bóng tối → các miệng phun rất KHÓ TIẾP CẬN.",
                   {"A": "✓ inaccessible = khó/không thể tiếp cận.", "B": "abundant = nhiều — không giải thích vì sao cần robot.",
                    "C": "fragile = dễ vỡ — bẫy: nghe hợp lý nhưng không liên quan đến áp suất & bóng tối.", "D": "conspicuous = dễ thấy — ngược với 'total darkness'."},
                   passage="Because deep-sea hydrothermal vents are so ______, scientists studying them must rely on remotely operated vehicles that can withstand crushing pressure and total darkness."),
        ],
    },
    {
        "id": "sat_sci_evidence", "exam": "SAT", "topic": "science", "skill": "Command of Evidence",
        "title": "Command of Evidence — giả thuyết, thí nghiệm & số liệu", "level": "Hard",
        "instructions": "Viết lại claim/hypothesis trước. Đáp án đúng phải nói TRỰC TIẾP về đúng mối quan hệ đó. Số liệu trong bảng là giả định để luyện tập.",
        "items": [
            choice("sse1", "Which finding, if true, would most directly support the researchers' hypothesis?",
                   ["A. Within a single city, great tits sang at higher pitches on noisy streets than on quiet streets.",
                    "B. City-dwelling great tits are slightly larger than forest-dwelling great tits.",
                    "C. Forest-dwelling great tits sing more songs per hour at dawn than city-dwelling birds do.",
                    "D. Traffic noise in many cities has increased over the past fifty years."], "A",
                   "Giả thuyết nối 2 yếu tố: tiếng ồn tần số thấp ↔ cao độ tiếng hót. Đáp án đúng so sánh trong CÙNG một thành phố (loại bỏ yếu tố khác) và chỉ thay đổi mức ồn.",
                   {"A": "✓ Biến số duy nhất khác nhau là mức ồn → hỗ trợ trực tiếp.", "B": "Kích thước cơ thể không liên quan đến giả thuyết.",
                    "C": "Số lượng bài hót ≠ cao độ.", "D": "Bẫy: có nhắc tiếng ồn nhưng không nói gì về cao độ tiếng hót."},
                   passage="Great tits are songbirds found in both forests and cities. Researchers hypothesized that city-dwelling great tits sing at higher pitches than forest-dwelling great tits because low-pitched songs are masked by the low-frequency noise of urban traffic."),
            choice("sse2", "Which choice most effectively uses data from the table to support the botanist's claim?",
                   ["A. Under low phosphorus, fungus A increased average height from 18 cm to 27 cm, but under high phosphorus, plants with fungus A were only 1 cm taller than plants without it.",
                    "B. Plants with fungus A grown with low phosphorus reached an average height of 27 cm.",
                    "C. Plants without fungus A grown with low phosphorus were the shortest in the study.",
                    "D. Adding phosphorus without fungus A increased average height from 18 cm to 26 cm."], "A",
                   "Claim: nấm A giúp cây CHỦ YẾU nhờ cung cấp phốt-pho → khi phốt-pho đã dồi dào thì nấm gần như không thêm lợi ích. Cần so sánh hiệu quả của nấm ở CẢ HAI mức phốt-pho.",
                   {"A": "✓ So sánh cả hai điều kiện: lợi ích lớn khi thiếu P, gần như không có khi đủ P.",
                    "B": "Đúng số liệu nhưng chỉ một điều kiện — không chứng minh 'mainly by phosphorus'.",
                    "C": "Đúng nhưng không liên quan đến cơ chế.",
                    "D": "Cho thấy phốt-pho quan trọng nhưng không nói gì về nấm A."},
                   passage="A botanist claims that fungus A, which lives on plant roots, boosts plant growth mainly by helping plants obtain phosphorus from the soil. If so, she reasons, the fungus should provide little additional benefit when phosphorus is already plentiful.",
                   table={"title": "Average plant height after six weeks (hypothetical data)",
                          "columns": ["Phosphorus level", "Fungus A", "Average height (cm)"],
                          "rows": [["Low", "Absent", "18"], ["Low", "Present", "27"], ["High", "Absent", "26"], ["High", "Present", "27"]]}),
            choice("sse3", "Which finding, if true, would most directly weaken the claim?",
                   ["A. Populations of the frog have declined just as steeply in areas where the fungus is absent as in areas where it is present.",
                    "B. The fungus has been detected in several other amphibian species in the region.",
                    "C. Frogs infected with the fungus often show visible damage to their skin.",
                    "D. Average temperatures in the mountain range have risen slightly in recent decades."], "A",
                   "Nếu nấm là nguyên nhân chính, nơi KHÔNG có nấm phải suy giảm ít hơn. Suy giảm như nhau ở cả hai nơi → nấm khó là nguyên nhân chính.",
                   {"A": "✓ Phép so sánh có/không có nấm cho kết quả như nhau → làm yếu trực tiếp.",
                    "B": "Không cho biết nấm có gây suy giảm không.", "C": "Nếu có, còn ủng hộ claim.",
                    "D": "Bẫy: gợi một nguyên nhân khác nhưng không chứng minh nấm KHÔNG phải nguyên nhân chính."},
                   passage="Some biologists claim that the decline of a frog species in a mountain range has been caused mainly by chytridiomycosis, a disease caused by a fungus that infects amphibians' skin."),
            choice("sse4", "Which choice most effectively uses data from the table to support the biologists' claim?",
                   ["A. The percentage of bleached colonies rose from 12% in 2015 to 61% in 2016, the peak of the heat event, before falling to 34% in 2017.",
                    "B. Only 8% of colonies were bleached in 2014.",
                    "C. Fewer colonies were bleached in 2017 than in 2016.",
                    "D. More than half of the colonies were bleached in every year shown."], "A",
                   "Claim: bùng phát tẩy trắng san hô TRÙNG với đợt nóng 2015–2016. Cần số liệu thể hiện tăng vọt đúng thời điểm đó.",
                   {"A": "✓ Thể hiện mức tăng vọt đúng năm đỉnh nắng nóng.", "B": "Một điểm dữ liệu trước sự kiện — không cho thấy 'surge'.",
                    "C": "Đúng nhưng chỉ nói giai đoạn sau, không chỉ ra sự trùng khớp.", "D": "SAI số liệu (2014, 2015, 2017 đều dưới 50%)."},
                   passage="Coral bleaching occurs when stressed corals expel the algae that live in their tissues. Marine biologists surveying a reef claim that a sharp increase in bleaching coincided with an unusually strong ocean heat event that peaked in 2016.",
                   table={"title": "Bleached coral colonies on a surveyed reef (hypothetical data)",
                          "columns": ["Year", "Colonies bleached (%)"],
                          "rows": [["2014", "8"], ["2015", "12"], ["2016", "61"], ["2017", "34"]]}),
        ],
    },
    # ---------------------------------------------------------------- LITERATURE
    {
        "id": "sat_lit_inference", "exam": "SAT", "topic": "literature", "skill": "Inferences & Evidence",
        "title": "Suy luận nhân vật & bằng chứng văn bản", "level": "Medium",
        "instructions": "Các đoạn văn được viết riêng cho bài tập này. Đáp án đúng phải dựa trên chi tiết CÓ trong văn bản, không suy diễn quá xa.",
        "items": [
            choice("sli1", "Based on the text, what can most reasonably be inferred about Elena?",
                   ["A. She is anxious about meeting someone who is arriving on the train.",
                    "B. She is annoyed that the train arrived late.",
                    "C. She does not want to meet anyone at the station.",
                    "D. She has forgotten why she came to the station."], "A",
                   "Đứng lên rồi ngồi xuống, vuốt váy lần thứ ba, tập trước lời chào rồi quên sạch → lo lắng, hồi hộp về cuộc gặp.",
                   {"A": "✓ Mọi chi tiết đều chỉ sự hồi hộp.", "B": "Không có chi tiết nào nói tàu trễ.",
                    "C": "Cô tập lời chào rất kỹ → cô muốn gặp.", "D": "Cô quên lời chào, không phải quên lý do đến ga."},
                   passage="When the train finally pulled into the station, Elena stood, sat down again, and smoothed her skirt for the third time. She had rehearsed the greeting a dozen times—cheerful, but not too cheerful—yet as the passengers began to step onto the platform, she found she could not remember a single word of it."),
            choice("sli2", "Based on the text, Grandfather's comment \"Adequate\" most likely",
                   ["A. conceals a greater enjoyment than he is willing to express.",
                    "B. reflects genuine dissatisfaction with Mother's cooking.",
                    "C. is intended to insult Mother in front of the family.",
                    "D. shows that he has little interest in food."], "A",
                   "Ông luôn xin bát thứ hai và lén vét sạch nồi → thực ra rất thích, chỉ là không nói ra.",
                   {"A": "✓ Hành động (xin thêm, vét nồi) mâu thuẫn với lời nói.", "B": "Hành động cho thấy ngược lại.",
                    "C": "Ông nói vậy với MỌI món — không nhắm vào Mẹ.", "D": "Vét sạch nồi = rất quan tâm đến món ăn."},
                   passage="Grandfather never praised a meal outright. \"Adequate,\" he would say of the finest roast, setting down his fork. But on the evenings when Mother made his favorite stew, he always asked for a second bowl, and once, long after everyone else had left the table, I saw him scrape the pot clean."),
            choice("sli3", "Which quotation from the story most effectively illustrates the narrator's claim?",
                   ["A. \"When a customer overpaid by mistake, Mr. Hale ran half a block in the rain to return the coins.\"",
                    "B. \"Mr. Hale opened his shop at six every morning and closed it at nine every night.\"",
                    "C. \"His shelves held more varieties of tea than any other shop in the district.\"",
                    "D. \"Mr. Hale raised his prices during the winter, when firewood was scarce.\""], "A",
                   "Claim: coi trọng lòng tin hơn lợi nhuận. Cần hành động mà ông CHỊU THIỆT (tiền, công sức) để giữ sự trung thực.",
                   {"A": "✓ Trả lại tiền thừa, chạy dưới mưa → lòng tin > lợi nhuận.", "B": "Chăm chỉ ≠ coi trọng lòng tin.",
                    "C": "Nói về hàng hoá, không về giá trị của ông.", "D": "Ngược lại: tăng giá lúc khan hiếm = đặt lợi nhuận lên trên."},
                   passage="In a story written for this practice set, the narrator claims that Mr. Hale, a shopkeeper, values his neighbors' trust more than he values profit."),
            choice("sli4", "Which choice best states the main idea of the text?",
                   ["A. The speaker hides sorrow from others while keeping up an appearance that all is well.",
                    "B. The speaker is preparing the house carefully for the arrival of guests.",
                    "C. The speaker regrets having locked a room that guests wanted to see.",
                    "D. The speaker is angry at guests who visit without being invited."], "A",
                   "'Căn phòng khoá' là ẩn dụ cho nỗi đau; 'quét hành lang mỗi ngày', 'nói nhà vẫn ổn' = giữ vẻ ngoài bình thường.",
                   {"A": "✓ Hiểu đúng ẩn dụ.", "B": "Đọc theo nghĩa đen, bỏ qua 'grief'.",
                    "C": "Không có sự hối tiếc nào.", "D": "Không có sự tức giận nào."},
                   passage="The following text is from a poem written for this practice set.\n\nI kept my grief in a locked room\nand swept the hallway every day;\nI told the guests the house was fine,\nand never let them pass that way."),
        ],
    },
    {
        "id": "sat_lit_tone", "exam": "SAT", "topic": "literature", "skill": "Words in Context (tone)",
        "title": "Words in Context — từ chỉ thái độ & giọng văn", "level": "Medium",
        "instructions": "Nhóm từ chỉ thái độ (tone words) xuất hiện rất nhiều trong đề SAT văn học. Chú ý sắc thái mạnh/nhẹ.",
        "items": [
            choice("slt1", "Which choice completes the text with the most logical and precise word?",
                   ["A. self-effacing", "B. boastful", "C. indifferent", "D. bitter"], "A",
                   "Cô khăng khăng rằng thành công là nhờ may mắn chứ không phải tài năng → khiêm tốn, tự hạ thấp mình.",
                   {"A": "✓ self-effacing = khiêm nhường, không muốn nhận công.", "B": "boastful = khoe khoang — ngược.",
                    "C": "indifferent = thờ ơ — nhưng cô có ý kiến rõ ràng (nhờ may mắn).", "D": "bitter = cay đắng — không có dấu hiệu."},
                   passage="Despite the critics' enthusiastic reviews, the author remained ______ about her novel's success, insisting that luck rather than talent had made the book popular."),
            choice("slt2", "Which choice completes the text with the most logical and precise word?",
                   ["A. flippant", "B. somber", "C. furious", "D. reverent"], "A",
                   "Kể chuyện gia đình phá sản bằng giọng vui vẻ, như thể mất nhà chỉ là chuyện bất tiện buồn cười → giọng xem nhẹ, cợt nhả.",
                   {"A": "✓ flippant = xem nhẹ chuyện nghiêm trọng.", "B": "somber = u ám — ngược với 'cheerful'.",
                    "C": "furious = giận dữ — không hợp.", "D": "reverent = tôn kính — không hợp."},
                   passage="The narrator's tone in the opening chapter is ______: he describes his family's financial ruin in cheerful detail, as though losing their home were merely an amusing inconvenience."),
            choice("slt3", "Which choice completes the text with the most logical and precise word?",
                   ["A. terse", "B. verbose", "C. effusive", "D. hostile"], "A",
                   "Trả lời câu hỏi dài bằng một dòng, đôi khi không trả lời → cực kỳ ngắn gọn.",
                   {"A": "✓ terse = cộc lốc, ngắn gọn.", "B": "verbose = dài dòng — ngược.",
                    "C": "effusive = bày tỏ dạt dào — ngược.", "D": "hostile = thù địch — quá mạnh, văn bản không cho thấy thái độ thù địch."},
                   passage="In her letters, the poet was famously ______; she answered even her admirers' long, eager questions with a single line, and sometimes with no reply at all."),
            choice("slt4", "Which choice completes the text with the most logical and precise word?",
                   ["A. ambiguous", "B. predictable", "C. tedious", "D. sentimental"], "A",
                   "Người đọc hiểu cảnh cuối theo hai cách trái ngược → kết thúc mơ hồ, đa nghĩa.",
                   {"A": "✓ ambiguous = có thể hiểu nhiều cách.", "B": "predictable = dễ đoán — không giải thích được hai cách hiểu.",
                    "C": "tedious = tẻ nhạt — không liên quan.", "D": "sentimental = uỷ mị — không liên quan đến việc diễn giải khác nhau."},
                   passage="Readers have long found the novel's ending ______: some interpret the final scene as a reconciliation between the two brothers, while others see it as a permanent farewell."),
        ],
    },
    # ---------------------------------------------------------------- ECONOMICS
    {
        "id": "sat_eco_data", "exam": "SAT", "topic": "economics", "skill": "Quantitative Evidence",
        "title": "Đọc bảng số liệu kinh tế (Quantitative Evidence)", "level": "Medium",
        "instructions": "Bẫy kinh điển: đáp án mô tả số liệu ĐÚNG nhưng không chứng minh được claim. Số liệu là giả định.",
        "items": [
            choice("sed1", "Which choice most effectively uses data from the table to support the economist's claim?",
                   ["A. From 2021 to 2022, inflation rose from 5.4% to 8.0% while unemployment fell from 5.1% to 3.9%.",
                    "B. Unemployment reached its highest level, 6.5%, in 2020.",
                    "C. Inflation was lower in 2020 than in any other year shown.",
                    "D. Both inflation and unemployment rose between 2019 and 2020."], "A",
                   "Claim: lạm phát tăng nhanh KHÔNG đi kèm thất nghiệp tăng. Cần đúng giai đoạn lạm phát tăng mạnh và chỉ ra thất nghiệp giảm.",
                   {"A": "✓ Đúng giai đoạn, đúng cả hai biến.", "B": "Đúng nhưng năm 2020 lạm phát thấp — không liên quan.",
                    "C": "Chỉ nói về lạm phát.", "D": "SAI: lạm phát GIẢM từ 2.1% xuống 1.8%."},
                   passage="An economist claims that in Country X, the recent period of rapid inflation was not accompanied by rising unemployment.",
                   table={"title": "Country X, 2019–2022 (hypothetical data)", "columns": ["Year", "Inflation (%)", "Unemployment (%)"],
                          "rows": [["2019", "2.1", "4.0"], ["2020", "1.8", "6.5"], ["2021", "5.4", "5.1"], ["2022", "8.0", "3.9"]]}),
            choice("sed2", "Which choice most effectively uses data from the table to illustrate the pattern?",
                   ["A. Food made up 32% of spending for low-income households but only 10% for high-income households.",
                    "B. Housing was the largest share of spending for every income group.",
                    "C. Middle-income households spent 30% of their budgets on housing.",
                    "D. High-income households spent a larger share on housing than on food."], "A",
                   "Mẫu hình (Engel's law): thu nhập tăng → TỶ TRỌNG chi cho thực phẩm giảm. Cần so sánh tỷ trọng thực phẩm giữa các nhóm thu nhập.",
                   {"A": "✓ So sánh đúng biến (food share) giữa thu nhập thấp và cao.", "B": "Đúng nhưng nói về nhà ở.",
                    "C": "Một điểm dữ liệu về nhà ở.", "D": "Đúng nhưng chỉ một nhóm, không thể hiện xu hướng theo thu nhập."},
                   passage="Engel's law, named after the nineteenth-century statistician Ernst Engel, holds that as household income rises, the share of spending devoted to food tends to fall, even if the total amount spent on food increases.",
                   table={"title": "Share of household spending by income group (hypothetical data)", "columns": ["Income group", "Food (%)", "Housing (%)"],
                          "rows": [["Low", "32", "35"], ["Middle", "18", "30"], ["High", "10", "24"]]}),
            choice("sed3", "Which choice most effectively uses data from the table to support the analyst's conclusion?",
                   ["A. Steel imports fell from 34 to 25 million tons while domestic steel production rose from 82 to 87 million tons.",
                    "B. Domestic steel production was 87 million tons in 2019.",
                    "C. Country Y imported 34 million tons of steel in 2017.",
                    "D. Domestic production was higher than imports in both years."], "A",
                   "Kết luận có 2 vế: nhập khẩu giảm VÀ sản xuất trong nước tăng. Chỉ một đáp án nêu đủ cả hai thay đổi.",
                   {"A": "✓ Có cả hai vế.", "B": "Một con số, không thể hiện thay đổi.",
                    "C": "Một con số trước thuế.", "D": "Đúng nhưng không thể hiện thay đổi sau thuế."},
                   passage="In 2018, Country Y imposed a tariff on imported steel. An analyst concludes that the tariff was followed both by a drop in steel imports and by an increase in domestic steel production.",
                   table={"title": "Steel in Country Y (million tons, hypothetical data)", "columns": ["Year", "Imports", "Domestic production"],
                          "rows": [["2017", "34", "82"], ["2019", "25", "87"]]}),
            choice("sed4", "Which choice most logically completes the text?",
                   ["A. lose a large share of its customers if it raised its price significantly.",
                    "B. attract more customers if it raised its price.",
                    "C. see no change in sales no matter how its price changed.",
                    "D. have no close substitutes available to consumers."], "A",
                   "Logic: nhiều sản phẩm thay thế gần giống → người mua dễ chuyển sang hãng khác khi giá tăng → cầu rất nhạy với giá.",
                   {"A": "✓ Suy ra trực tiếp từ lập luận.", "B": "Ngược logic.",
                    "C": "Ngược với 'highly sensitive to price'.", "D": "Mâu thuẫn với 'dozens of nearly identical competitors'."},
                   passage="When a good has many close substitutes, consumers can easily switch to alternatives if its price rises, so demand for the good tends to be highly sensitive to price. A brand of table salt that competes with dozens of nearly identical brands would therefore most likely ______"),
        ],
    },
    {
        "id": "sat_eco_logic", "exam": "SAT", "topic": "economics", "skill": "Transitions & Logic",
        "title": "Từ nối & logic lập luận kinh tế", "level": "Easy",
        "instructions": "Xác định quan hệ giữa hai câu (tương phản, nhân quả, bổ sung, ví dụ) TRƯỚC khi đọc đáp án.",
        "items": [
            choice("sel1", "Which choice completes the text with the most logical transition?",
                   ["A. Conversely,", "B. Similarly,", "C. For example,", "D. Thus,"], "A",
                   "Câu 1: hạ lãi suất để kích thích chi tiêu. Câu 2: nền kinh tế tăng trưởng nóng thì TĂNG lãi suất — hành động ngược chiều.",
                   {"A": "✓ Quan hệ đối lập.", "B": "Hai hành động ngược nhau, không tương tự.",
                    "C": "Câu 2 không phải ví dụ của câu 1.", "D": "Câu 2 không phải hệ quả của câu 1."},
                   passage="Central banks often lower interest rates to encourage borrowing and spending when an economy slows down. ______ when an economy is growing so quickly that prices are rising sharply, central banks tend to raise interest rates."),
            choice("sel2", "Which choice completes the text with the most logical transition?",
                   ["A. However,", "B. Moreover,", "C. Therefore,", "D. Likewise,"], "A",
                   "Người tiêu dùng NÓI thích sản phẩm xanh, nhưng hành vi mua THỰC TẾ cho thấy ít người chịu trả thêm → tương phản lời nói vs hành động.",
                   {"A": "✓ Tương phản.", "B": "Bổ sung cùng chiều — sai.", "C": "Không phải hệ quả.", "D": "Không tương tự."},
                   passage="In surveys, many consumers say that they prefer to buy environmentally friendly products. ______ studies of actual purchases show that relatively few shoppers are willing to pay more than a small premium for such products."),
            choice("sel3", "Which choice completes the text with the most logical transition?",
                   ["A. Consequently,", "B. Nevertheless,", "C. In contrast,", "D. Similarly,"], "A",
                   "Giá nhiên liệu tăng → chi phí vận chuyển tăng → giá nhiều mặt hàng tăng theo: chuỗi nhân quả.",
                   {"A": "✓ Kết quả.", "B": "Báo hiệu tương phản — sai.", "C": "Không có sự đối lập.", "D": "Câu 2 là hệ quả, không phải hiện tượng tương tự."},
                   passage="Rising fuel prices increase the cost of transporting goods from farms and factories to stores. ______ the prices of many products that have little to do with energy, such as fruit and furniture, tend to rise as well."),
            choice("sel4", "Which choice completes the text with the most logical transition?",
                   ["A. For instance,", "B. Instead,", "C. Nonetheless,", "D. Meanwhile,"], "A",
                   "Câu 1: nêu khái niệm 'trợ cấp có thể làm thay đổi lựa chọn sản xuất'. Câu 2: một trường hợp cụ thể (trợ cấp ngô) → ví dụ.",
                   {"A": "✓ Ví dụ minh hoạ.", "B": "Không có sự thay thế nào.", "C": "Không có tương phản.", "D": "Không phải hai sự việc song song về thời gian."},
                   passage="Government subsidies can change what producers choose to make. ______ when a government pays farmers a subsidy for every ton of corn they grow, some farmers may switch fields from other crops to corn."),
        ],
    },
    # ---------------------------------------------------------------- HISTORY & CIVICS
    {
        "id": "sat_his_wic", "exam": "SAT", "topic": "history", "skill": "Words in Context",
        "title": "Words in Context — từ vựng trong văn bản lịch sử & chính trị", "level": "Medium",
        "instructions": "Văn bản lịch sử hay dùng từ chỉ quyền lực, luật pháp và thái độ chính trị. Tự điền một từ của bạn trước khi xem đáp án.",
        "items": [
            choice("shw1", "Which choice completes the text with the most logical and precise word?",
                   ["A. ratified", "B. drafted", "C. vetoed", "D. ignored"], "A",
                   "Hiến pháp chỉ có hiệu lực khi đủ 9/13 bang CHẤP THUẬN chính thức → 'ratified' (phê chuẩn).",
                   {"A": "✓ ratify = phê chuẩn chính thức.", "B": "draft = soạn thảo — Hiến pháp đã được soạn xong ở Philadelphia.",
                    "C": "veto = phủ quyết — ngược nghĩa.", "D": "ignore = phớt lờ — không thể khiến Hiến pháp có hiệu lực."},
                   passage="The US Constitution, signed in Philadelphia in 1787, did not take effect immediately. Under its own terms, it became binding only after nine of the thirteen states had formally ______ it, a threshold reached when New Hampshire approved the document in June 1788."),
            choice("shw2", "Which choice completes the text with the most logical and precise word?",
                   ["A. contentious", "B. unanimous", "C. trivial", "D. obscure"], "A",
                   "Cuộc tranh luận kéo dài nhiều tháng, nhiều bang đòi thêm Tuyên ngôn Nhân quyền → vấn đề GÂY TRANH CÃI.",
                   {"A": "✓ contentious = gây tranh cãi.", "B": "unanimous = nhất trí — mâu thuẫn với 'months of debate'.",
                    "C": "trivial = vặt vãnh — mâu thuẫn với mức độ tranh luận.", "D": "obscure = ít người biết — không hợp."},
                   passage="Ratification of the Constitution was a ______ process: in several states, delegates debated for months, and some agreed to approve the document only after supporters promised to add a bill of rights protecting individual liberties."),
            choice("shw3", "Which choice completes the text with the most logical and precise word?",
                   ["A. curtail", "B. expand", "C. celebrate", "D. document"], "A",
                   "Mục đích của phân quyền và kiểm soát lẫn nhau là ngăn một nhánh trở nên quá mạnh → HẠN CHẾ quyền lực.",
                   {"A": "✓ curtail = cắt giảm, hạn chế.", "B": "expand = mở rộng — ngược với mục đích.",
                    "C": "celebrate = tôn vinh — không hợp.", "D": "document = ghi chép — không giải thích được 'so that no single branch'."},
                   passage="The framers designed a system of checks and balances to ______ the power of each branch of government, so that no single branch could dominate the others."),
            choice("shw4", "Which choice completes the text with the most logical and precise word?",
                   ["A. pivotal", "B. marginal", "C. accidental", "D. redundant"], "A",
                   "Phán quyết làm thay đổi cách cả nước hiểu quyền công dân và được trích dẫn trong hàng trăm vụ án sau đó → mang tính BƯỚC NGOẶT.",
                   {"A": "✓ pivotal = then chốt, mang tính bước ngoặt.", "B": "marginal = không đáng kể — ngược.",
                    "C": "accidental = tình cờ — không liên quan.", "D": "redundant = thừa — mâu thuẫn với tầm ảnh hưởng."},
                   passage="Historians regard the 1954 decision in Brown v. Board of Education as ______: it reshaped how Americans understood equal protection under the law and was cited in hundreds of later cases."),
        ],
    },
    {
        "id": "sat_his_texts", "exam": "SAT", "topic": "history", "skill": "Cross-Text & Purpose",
        "title": "Hai văn bản & mục đích lập luận lịch sử", "level": "Hard",
        "instructions": "Với Cross-Text: tóm tắt luận điểm của từng văn bản bằng một câu trước. Với câu hỏi mục đích: hỏi 'tác giả viết câu này để làm gì?'.",
        "items": [
            choice("sht1", "Based on the texts, how would the author of Text 2 most likely respond to the claim in Text 1?",
                   ["A. By arguing that the claim overlooks the role ordinary workers played in the strike's outcome",
                    "B. By agreeing that the strike succeeded mainly because of national labor leaders",
                    "C. By claiming that the strike had no lasting effect on working conditions",
                    "D. By suggesting that historians should not study labor disputes"], "A",
                   "Text 1 quy thành công cho các lãnh đạo công đoàn toàn quốc. Text 2 dùng thư từ và nhật ký cho thấy chính công nhân địa phương tự tổ chức → Text 1 bỏ qua vai trò của họ.",
                   {"A": "✓ Khớp với bằng chứng của Text 2 về công nhân địa phương.", "B": "Ngược với Text 2.",
                    "C": "Text 2 không bàn về tác động lâu dài.", "D": "Quá cực đoan."},
                   passage="Text 1\nMany early accounts of the 1912 textile strike in Lawrence, Massachusetts, credited its success to the national labor organizers who arrived to lead it, portraying the mostly immigrant workforce as followers.\n\nText 2\nMore recent historians have drawn on workers' letters, diaries, and meeting records to show that local workers, many of them women, organized picket lines, ran relief kitchens, and made key decisions themselves, often before outside organizers arrived."),
            choice("sht2", "Which choice best describes the main purpose of the text?",
                   ["A. To explain why a widely repeated claim about a historical figure is inaccurate",
                    "B. To argue that Napoleon was the greatest military leader in history",
                    "C. To describe how height was measured in the nineteenth century",
                    "D. To summarize Napoleon's military campaigns in chronological order"], "A",
                   "Văn bản nêu một niềm tin phổ biến (Napoleon rất thấp) rồi giải thích nguồn gốc sai lầm (khác biệt đơn vị đo và tranh biếm họa) → mục đích là đính chính.",
                   {"A": "✓ Đính chính một nhận định sai.", "B": "Văn bản không đánh giá tài quân sự.",
                    "C": "Đơn vị đo chỉ là một phần của lời giải thích.", "D": "Không kể lại chiến dịch nào."},
                   passage="Napoleon Bonaparte is often remembered as unusually short, but this reputation appears to rest largely on a misunderstanding. His height was recorded as 5 feet 2 inches in French units, which were longer than English inches; converted, he stood about 5 feet 7 inches, roughly average for a Frenchman of his time. British cartoonists, who frequently depicted him as tiny, helped fix the image in popular memory."),
            choice("sht3", "Which finding, if true, would most directly support the historian's claim?",
                   ["A. In the decade after the bridge opened, the number of businesses in towns along its route grew far faster than in similar towns farther away.",
                    "B. The bridge was the longest of its kind when it was completed.",
                    "C. Several workers were injured during the bridge's construction.",
                    "D. The bridge was later repainted in a different color."], "A",
                   "Luận điểm: cây cầu thúc đẩy kinh tế các thị trấn trên tuyến. Cần so sánh thị trấn trên tuyến với thị trấn tương tự ở xa, sau khi cầu mở.",
                   {"A": "✓ So sánh có nhóm đối chứng, đúng biến số kinh tế.", "B": "Kỷ lục kỹ thuật, không phải tác động kinh tế.",
                    "C": "Không liên quan.", "D": "Không liên quan."},
                   passage="A historian claims that the opening of a major bridge in 1883 stimulated economic growth in the towns along its route."),
            choice("sht4", "Which choice best states the function of the second sentence (\"Yet the law...\") in the text as a whole?",
                   ["A. It introduces a limitation that complicates the positive assessment in the previous sentence.",
                    "B. It provides an example supporting the previous sentence.",
                    "C. It restates the main claim of the text in different words.",
                    "D. It describes the reaction of voters to the law."], "A",
                   "Câu trước: luật được ca ngợi là bước tiến lớn. 'Yet' + hạn chế (nhiều người vẫn bị loại trừ) → làm phức tạp đánh giá tích cực.",
                   {"A": "✓ 'Yet' báo hiệu giới hạn của đánh giá tích cực.", "B": "Không phải ví dụ cùng chiều.",
                    "C": "Không phải nhắc lại.", "D": "Không nói về phản ứng cử tri."},
                   passage="The Voting Rights Act of 1965 is widely regarded as one of the most effective civil rights laws in US history, quickly increasing voter registration among Black citizens in the South. Yet the law did not end all barriers to voting: disputes over its enforcement and scope have continued for decades, reaching the Supreme Court as recently as 2013."),
        ],
    },
    # ---------------------------------------------------------------- HUMANITIES & ARTS
    {
        "id": "sat_art_wic", "exam": "SAT", "topic": "arts", "skill": "Words in Context",
        "title": "Words in Context — ngôn ngữ phê bình nghệ thuật", "level": "Medium",
        "instructions": "Văn bản phê bình nghệ thuật dùng nhiều tính từ đánh giá. Chú ý sắc thái khen/chê và mức độ mạnh/nhẹ.",
        "items": [
            choice("saw1", "Which choice completes the text with the most logical and precise word?",
                   ["A. derivative", "B. groundbreaking", "C. luminous", "D. meticulous"], "A",
                   "Nhà phê bình cho rằng tranh chỉ lặp lại kỹ thuật của các bậc thầy đi trước, không thêm gì mới → thiếu tính độc đáo.",
                   {"A": "✓ derivative = bắt chước, thiếu độc đáo.", "B": "groundbreaking = đột phá — ngược.",
                    "C": "luminous = rực sáng — lời khen về màu sắc, không hợp.", "D": "meticulous = tỉ mỉ — lời khen, không phải lời chê về sự thiếu mới mẻ."},
                   passage="Some critics dismissed the young painter's early landscapes as ______, arguing that they simply repeated techniques perfected by earlier masters without adding anything new."),
            choice("saw2", "Which choice completes the text with the most logical and precise word?",
                   ["A. austere", "B. ornate", "C. chaotic", "D. whimsical"], "A",
                   "Không trang trí, chỉ tường bê tông trơn và vài cửa sổ → phong cách khắc khổ, giản dị.",
                   {"A": "✓ austere = giản dị đến khắc khổ.", "B": "ornate = trang trí cầu kỳ — ngược.",
                    "C": "chaotic = hỗn loạn — không có dấu hiệu.", "D": "whimsical = kỳ quặc vui nhộn — không hợp."},
                   passage="The chapel's interior is strikingly ______: there are no paintings or carvings, only bare concrete walls, a simple wooden bench, and a few narrow windows that admit thin bands of light."),
            choice("saw3", "Which choice completes the text with the most logical and precise word?",
                   ["A. reinterpreted", "B. abandoned", "C. forgot", "D. concealed"], "A",
                   "Giữ cốt truyện gốc nhưng chuyển bối cảnh sang thành phố hiện đại → DIỄN GIẢI LẠI tác phẩm cũ.",
                   {"A": "✓ reinterpret = diễn giải lại theo cách mới.", "B": "abandon = từ bỏ — mâu thuẫn với 'kept the plot'.",
                    "C": "forget = quên — vô nghĩa.", "D": "conceal = che giấu — không hợp."},
                   passage="The choreographer ______ a nineteenth-century ballet for contemporary audiences, keeping its original plot but moving the story from a royal court to a crowded modern city."),
            choice("saw4", "Which choice completes the text with the most logical and precise word?",
                   ["A. eclectic", "B. uniform", "C. sparse", "D. predictable"], "A",
                   "Kết hợp jazz, nhạc dân gian Tây Phi và âm thanh điện tử → phong cách CHIẾT TRUNG, pha trộn nhiều nguồn.",
                   {"A": "✓ eclectic = pha trộn nhiều nguồn.", "B": "uniform = đồng nhất — ngược.",
                    "C": "sparse = thưa thớt — không liên quan.", "D": "predictable = dễ đoán — không hợp."},
                   passage="The album's sound is notably ______, blending jazz harmonies, West African folk rhythms, and electronic textures into a style that resists easy classification."),
        ],
    },
    {
        "id": "sat_art_evidence", "exam": "SAT", "topic": "arts", "skill": "Evidence & Inference",
        "title": "Bằng chứng & suy luận về tác phẩm nghệ thuật", "level": "Medium",
        "instructions": "Đáp án đúng phải nói trực tiếp về đúng luận điểm. Số liệu là giả định.",
        "items": [
            choice("sae1", "Which choice most effectively uses data from the table to support the curator's claim?",
                   ["A. Attendance at the exhibition with an audio guide rose from 1,200 to 2,100 per week, while attendance at the exhibition without one stayed near 1,000.",
                    "B. The exhibition without an audio guide had about 1,000 visitors per week.",
                    "C. Both exhibitions had more than 900 visitors per week in March.",
                    "D. The exhibition with an audio guide had 2,100 visitors in May."], "A",
                   "Luận điểm: hướng dẫn âm thanh làm tăng lượng khách. Cần so sánh xu hướng của triển lãm CÓ và KHÔNG có hướng dẫn trong cùng thời gian.",
                   {"A": "✓ So sánh xu hướng giữa hai nhóm.", "B": "Chỉ một nhóm.", "C": "Không cho thấy tác động.", "D": "Một con số, không có so sánh."},
                   passage="A museum curator claims that adding a free audio guide in April increased weekly attendance at the museum's photography exhibition.",
                   table={"title": "Average weekly visitors (hypothetical data)", "columns": ["Month", "Photography (audio guide added in April)", "Sculpture (no audio guide)"],
                          "rows": [["March", "1,200", "950"], ["April", "1,650", "1,020"], ["May", "2,100", "990"]]}),
            choice("sae2", "Based on the text, what can most reasonably be inferred about the mural?",
                   ["A. Its meaning for viewers has changed as the neighborhood around it has changed.",
                    "B. It was painted to advertise a local business.",
                    "C. It will soon be painted over.",
                    "D. The artist regrets painting it."], "A",
                   "Ban đầu là lời phản đối việc đóng cửa nhà máy; ngày nay dân mới coi là biểu tượng lịch sử khu phố → ý nghĩa thay đổi theo khu phố.",
                   {"A": "✓ Được hỗ trợ bởi hai cách hiểu ở hai thời điểm.", "B": "Không có chi tiết nào.",
                    "C": "Dự đoán tương lai vô căn cứ.", "D": "Không có thông tin về cảm xúc của họa sĩ."},
                   passage="When the mural was painted in 1979, it was understood as a protest against the closing of the neighborhood's largest factory. Today, many newer residents, who never knew the factory, describe the mural simply as a symbol of the neighborhood's history and pride."),
            choice("sae3", "Which quotation from a review most effectively illustrates the claim?",
                   ["A. \"Each scene is lit by a single lamp, so that faces emerge from deep shadow like figures in an old painting.\"",
                    "B. \"The play runs just under two hours, with one intermission.\"",
                    "C. \"Tickets sold out within a week of the announcement.\"",
                    "D. \"The lead actor previously starred in a television drama.\""], "A",
                   "Luận điểm: đạo diễn dùng ánh sáng gợi nhớ hội họa cổ điển. Chỉ một trích dẫn nói về ánh sáng và so sánh với tranh.",
                   {"A": "✓ Ánh sáng + so sánh với hội họa.", "B": "Thời lượng.", "C": "Doanh thu vé.", "D": "Tiểu sử diễn viên."},
                   passage="A theater critic claims that the director of a new production uses lighting to evoke the look of classical paintings."),
            choice("sae4", "Which choice most logically completes the text?",
                   ["A. may have reached far more people through prints than through paintings.",
                    "B. never produced any paintings during his career.",
                    "C. disliked the printmaking process.",
                    "D. sold his paintings at lower prices than his prints."], "A",
                   "Một bản khắc có thể in hàng trăm bản và bán rẻ; tranh sơn dầu chỉ có một bức → tác phẩm in có thể đến với nhiều người hơn.",
                   {"A": "✓ Suy luận trực tiếp.", "B": "Mâu thuẫn: văn bản nói ông vẽ tranh sơn dầu.",
                    "C": "Không có thông tin.", "D": "Ngược: bản in mới là thứ rẻ."},
                   passage="The artist created both oil paintings, each of which existed as a single original, and engravings, from which hundreds of inexpensive prints could be made and sold. As a result, the artist ______"),
        ],
    },
    # ---------------------------------------------------------------- PSYCHOLOGY & SOCIAL SCIENCE
    {
        "id": "sat_psy_design", "exam": "SAT", "topic": "psychology", "skill": "Research Design & Evidence",
        "title": "Đọc thiết kế nghiên cứu: nhóm đối chứng, tương quan & nhân quả", "level": "Hard",
        "instructions": "Câu hỏi tâm lý học thường kiểm tra: có nhóm đối chứng không? Tương quan có phải nhân quả không? Kết luận có vượt quá dữ liệu không?",
        "items": [
            choice("spd1", "Which finding, if true, would most directly weaken the researchers' conclusion?",
                   ["A. Students who already had higher grades before the study were much more likely to choose to join the meditation program.",
                    "B. The meditation sessions lasted fifteen minutes each.",
                    "C. Some students said they enjoyed the meditation sessions.",
                    "D. The study took place during the spring semester."], "A",
                   "Kết luận: thiền làm tăng điểm. Nhưng học sinh TỰ CHỌN tham gia. Nếu người vốn điểm cao hay chọn tham gia, khác biệt có thể do sự tự chọn, không phải do thiền.",
                   {"A": "✓ Chỉ ra yếu tố gây nhiễu (selection bias).", "B": "Chi tiết không ảnh hưởng kết luận.",
                    "C": "Cảm nhận không phải bằng chứng về điểm số.", "D": "Không liên quan."},
                   passage="Researchers found that high school students who chose to join an optional meditation program earned higher grades at the end of the year than students who did not join. They concluded that meditation improves academic performance."),
            choice("spd2", "Which choice best describes why the researchers randomly assigned participants to groups?",
                   ["A. To make the groups similar in other respects, so differences in results could be attributed to the treatment",
                    "B. To ensure that every participant received the treatment",
                    "C. To increase the number of people in the study",
                    "D. To allow participants to choose the group they preferred"], "A",
                   "Phân nhóm ngẫu nhiên giúp hai nhóm tương đương về các đặc điểm khác → khác biệt về kết quả có thể quy cho can thiệp.",
                   {"A": "✓ Mục đích của random assignment.", "B": "Ngược: chỉ một nhóm nhận can thiệp.",
                    "C": "Không làm tăng số người.", "D": "Ngược với 'random'."},
                   passage="In a study of whether handwriting notes improves memory compared with typing them, researchers randomly assigned participants either to take notes by hand or to type them on laptops during the same lecture."),
            choice("spd3", "Which choice most effectively uses data from the table to support the researchers' hypothesis?",
                   ["A. Participants who slept 8 hours recalled 74% of the words, compared with only 51% for those who slept 5 hours.",
                    "B. Participants who slept 6.5 hours recalled 63% of the words.",
                    "C. All groups recalled more than half of the words.",
                    "D. The study included three sleep conditions."], "A",
                   "Giả thuyết: ngủ nhiều hơn → nhớ tốt hơn. Cần so sánh mức ngủ cao và thấp.",
                   {"A": "✓ So sánh hai đầu của dữ liệu, đúng xu hướng.", "B": "Một điểm dữ liệu.",
                    "C": "Đúng nhưng không cho thấy xu hướng.", "D": "Mô tả thiết kế, không phải kết quả."},
                   passage="Researchers hypothesized that the amount of sleep people get after learning a list of words affects how many of the words they can recall the next day.",
                   table={"title": "Next-day recall by hours of sleep (hypothetical data)", "columns": ["Hours of sleep", "Words recalled (%)"],
                          "rows": [["5", "51"], ["6.5", "63"], ["8", "74"]]}),
            choice("spd4", "Which choice most logically completes the text?",
                   ["A. ice cream sales and drowning may both increase because of a third factor, such as hot weather.",
                    "B. eating ice cream causes people to drown.",
                    "C. drowning causes people to buy more ice cream.",
                    "D. the data on ice cream sales must be incorrect."], "A",
                   "Ví dụ kinh điển về tương quan ≠ nhân quả: hai biến cùng tăng vì một yếu tố thứ ba (thời tiết nóng).",
                   {"A": "✓ Biến thứ ba giải thích cả hai.", "B": "Nhầm tương quan thành nhân quả.",
                    "C": "Nhân quả ngược, vô lý.", "D": "Không có lý do nghi ngờ dữ liệu."},
                   passage="In many cities, monthly ice cream sales and the number of drowning incidents rise and fall together. Statisticians caution, however, that this correlation does not mean one causes the other; instead, ______"),
        ],
    },
    {
        "id": "sat_psy_conventions", "exam": "SAT", "topic": "psychology", "skill": "Standard English Conventions",
        "title": "Ngữ pháp SAT trong văn bản khoa học xã hội", "level": "Medium",
        "instructions": "Bốn câu Boundaries và Form/Structure/Sense. Tìm chủ ngữ thật và đếm mệnh đề độc lập trước khi chọn.",
        "items": [
            choice("spc1", "Which choice completes the text so that it conforms to the conventions of Standard English?",
                   ["A. shows", "B. show", "C. have shown", "D. are showing"], "A",
                   "Chủ ngữ thật: 'research' (danh từ không đếm được, số ít). Cụm 'on the effects of social media…' chỉ bổ nghĩa.",
                   {"A": "✓ research … shows.", "B": "Bẫy: bị 'teenagers' đánh lừa.", "C": "Số nhiều.", "D": "Số nhiều."},
                   passage="Recent research on the effects of social media use among teenagers ______ that the relationship between screen time and well-being is more complex than many headlines suggest."),
            choice("spc2", "Which choice completes the text so that it conforms to the conventions of Standard English?",
                   ["A. bias:", "B. bias,", "C. bias", "D. bias, which"], "A",
                   "Sau 'bias' là phần giải thích cho khái niệm vừa nêu; trước đó là mệnh đề độc lập hoàn chỉnh → dấu hai chấm.",
                   {"A": "✓ ':' giới thiệu phần giải thích sau một mệnh đề độc lập.", "B": "Comma splice (sau đó là mệnh đề độc lập).",
                    "C": "Run-on.", "D": "'which the tendency…' sai cấu trúc."},
                   passage="Psychologists call this pattern confirmation ______ the tendency to notice and remember information that supports what we already believe."),
            choice("spc3", "Which choice completes the text so that it conforms to the conventions of Standard English?",
                   ["A. their", "B. its", "C. his or her", "D. it's"], "A",
                   "Đại từ thay cho 'participants' (số nhiều) → 'their'.",
                   {"A": "✓ participants … their.", "B": "Số ít.", "C": "Số ít.", "D": "'it's' = it is."},
                   passage="Before the experiment began, participants were asked to rate ______ own level of confidence on a scale from 1 to 10."),
            choice("spc4", "Which choice completes the text so that it conforms to the conventions of Standard English?",
                   ["A. study, published in 2015,", "B. study published in 2015,", "C. study, published in 2015", "D. study; published in 2015,"], "A",
                   "'published in 2015' là thông tin bổ sung không thiết yếu → đặt giữa CẶP dấu phẩy.",
                   {"A": "✓ Cặp dấu phẩy.", "B": "Thiếu dấu phẩy mở.", "C": "Thiếu dấu phẩy đóng.", "D": "Dấu ';' tách chủ ngữ khỏi động từ."},
                   passage="The ______ attempted to repeat one hundred earlier psychology experiments and found that many of the original results could not be reproduced."),
        ],
    },
]


# =============================================================================
# IELTS — KỸ NĂNG
# =============================================================================
IELTS_SKILLS: List[Dict[str, Any]] = [
    {"id": "reading", "icon": "📗", "name_vi": "Reading", "name_en": "Reading",
     "desc_vi": "True/False/Not Given, Matching Headings, Sentence Completion — các dạng đặc trưng của IELTS Reading."},
    {"id": "writing", "icon": "✍️", "name_vi": "Writing", "name_en": "Writing",
     "desc_vi": "Task 1, Task 2 và các bài luyện kỹ năng nhỏ (paraphrase). AI nhận xét theo 4 tiêu chí."},
    {"id": "vocab", "icon": "🧩", "name_vi": "Từ vựng & Ngữ pháp", "name_en": "Vocabulary & Grammar",
     "desc_vi": "Word form, collocation — cách dùng từ chính xác để tăng band Lexical Resource."},
]

_PASSAGE_GREEN = [
    "Over the past two decades, city planners have paid increasing attention to urban green spaces such as parks, tree-lined streets and community gardens. Once valued mainly for their appearance, these spaces are now seen as part of a city's essential infrastructure.",
    "One reason is temperature. Paved surfaces and buildings absorb heat during the day and release it at night, so dense city centres are often noticeably warmer than surrounding rural areas, a pattern known as the urban heat island effect. Trees reduce this effect by providing shade and by releasing water vapour through their leaves.",
    "Researchers have also linked access to green space with residents' well-being. Several large studies have found that people living near parks report lower levels of stress, although scientists caution that such studies show an association rather than proof that green space itself causes the improvement.",
    "Green spaces are not equally distributed, however. In many cities, wealthier neighbourhoods have far more tree cover than poorer ones. Some planners now use tree-cover maps to decide where new planting will bring the greatest benefit.",
    "Creating new parks in crowded cities is expensive, as land is scarce. As a result, some cities have turned to smaller interventions, such as planting trees along existing streets or converting unused rooftops into gardens.",
]

_PASSAGE_PAPER = [
    "Paper is traditionally credited to Cai Lun, an official at the Chinese imperial court, who in about 105 CE reported a method of making sheets from tree bark, hemp and old fishing nets. Archaeological finds, however, suggest that simpler forms of paper existed in China at least two centuries earlier.",
    "For hundreds of years, the technique remained largely within East Asia. It spread to Korea and Japan and, by the eighth century, had reached Central Asia. From there, papermaking travelled to the Islamic world, where cities such as Baghdad became important centres of production.",
    "In the Islamic world, paper gradually replaced parchment and papyrus for official records and books. Because it was cheaper than parchment, which was made from animal skin, it made written material more widely available and supported the growth of libraries and scholarship.",
    "Paper mills appeared in Spain and Italy by the twelfth and thirteenth centuries. European makers introduced water-powered machinery to beat the fibres, increasing output. Even so, paper remained relatively costly, since it was still made from linen and cotton rags, which were in limited supply.",
    "This shortage was eventually solved in the nineteenth century, when inventors developed methods for producing paper from wood pulp. Wood was abundant, and the new process allowed paper to be made on an industrial scale, making newspapers and books cheap enough for ordinary readers.",
]

_PASSAGE_SLEEP = (
    "Scientists have long suspected that sleep plays a role in memory, and research over recent decades has strengthened this view. "
    "During the day, new information is first stored in a brain region called the hippocampus, which acts as a temporary holding area. "
    "During deep sleep, the brain appears to replay recent experiences, and this replay is thought to help transfer memories to the cortex, "
    "where they can be stored for the long term. In laboratory studies, participants who slept after learning a list of word pairs typically "
    "remembered more of them the next day than participants who stayed awake for the same length of time. Sleep does not simply protect memories "
    "from fading; some studies suggest it can also help people notice hidden patterns in information they have learned. Experts therefore advise "
    "students to avoid staying up all night before examinations, since losing sleep may undo much of the benefit of late-night study."
)

_PASSAGE_WOLVES = [
    "In 1995 and 1996, after an absence of roughly seventy years, grey wolves were released into Yellowstone National Park in the United States. Wolves had been deliberately eliminated from the park in the early twentieth century, when they were widely regarded as dangerous pests.",
    "In the decades without wolves, elk populations had grown large and grazed heavily on young willow and aspen trees, particularly along rivers and streams. Some scientists argued that this browsing prevented new trees from establishing themselves and changed the character of the riverbanks.",
    "After the wolves returned, a number of researchers reported that young trees were recovering in some areas. They proposed that wolves did more than reduce elk numbers: by making certain open areas risky, the predators created a so-called landscape of fear, encouraging elk to avoid places where they could easily be ambushed. This chain of effects, passing from a top predator down to plants, is known as a trophic cascade.",
    "Later studies, however, suggested that the story was more complicated. Measurements across the park showed that recovery was slower and more uneven than early reports had implied, and that other factors, including drought, the return of bears and cougars, and human hunting outside the park, had also reduced elk numbers. Many ecologists now see Yellowstone as evidence that predators matter, but not as proof that reintroducing them can quickly restore an ecosystem.",
]

IELTS_EXERCISES: List[Dict[str, Any]] = [
    # ---------------------------------------------------------------- READING
    {
        "id": "ielts_r_tfng", "exam": "IELTS", "skill": "reading", "title": "True / False / Not Given — Urban Green Spaces",
        "level": "Band 6–7", "paragraphs": _PASSAGE_GREEN,
        "instructions": "Do the following statements agree with the information in the passage? Choose TRUE if the statement agrees with the information, FALSE if it contradicts the information, NOT GIVEN if there is no information on this.",
        "items": [
            choice("rt1", "Urban green spaces were once valued mainly for how they looked.", TFNG, "TRUE",
                   "Đoạn A: 'Once valued mainly for their appearance' — trùng ý (paraphrase: appearance = how they looked)."),
            choice("rt2", "City centres are usually cooler than nearby rural areas at night.", TFNG, "FALSE",
                   "Đoạn B nói thành phố thường ẤM hơn vùng nông thôn xung quanh, và toà nhà toả nhiệt vào ban đêm → mâu thuẫn trực tiếp."),
            choice("rt3", "Trees lower temperatures partly by releasing water vapour.", TFNG, "TRUE",
                   "Đoạn B: 'by releasing water vapour through their leaves'."),
            choice("rt4", "Studies have proved that living near a park causes lower stress levels.", TFNG, "FALSE",
                   "Đoạn C: các nhà khoa học lưu ý nghiên cứu chỉ cho thấy MỐI LIÊN HỆ chứ KHÔNG chứng minh quan hệ nhân quả → 'proved… causes' mâu thuẫn. Bẫy kinh điển: từ 'proved'."),
            choice("rt5", "Poorer neighbourhoods usually receive more funding for tree planting.", TFNG, "NOT GIVEN",
                   "Đoạn D nói khu giàu có nhiều cây hơn và planner dùng bản đồ để quyết định nơi trồng, nhưng KHÔNG nói gì về việc khu nghèo nhận nhiều ngân sách hơn."),
            choice("rt6", "Rooftop gardens are more popular with residents than traditional parks.", TFNG, "NOT GIVEN",
                   "Đoạn E chỉ nói một số thành phố chuyển mái nhà bỏ trống thành vườn; không có so sánh mức độ yêu thích."),
        ],
    },
    {
        "id": "ielts_r_headings", "exam": "IELTS", "skill": "reading", "title": "Matching Headings — The Spread of Paper",
        "level": "Band 6.5–7.5", "paragraphs": _PASSAGE_PAPER,
        "instructions": "Choose the correct heading for each paragraph from the list of headings. There are more headings than paragraphs.",
        "items": [
            choice(f"rh{i + 1}", f"Paragraph {L}",
                   ["i. A cheaper material changes access to knowledge",
                    "ii. Questions about the origin of an invention",
                    "iii. Machinery increases production but costs stay high",
                    "iv. A new raw material makes mass production possible",
                    "v. The slow journey westward",
                    "vi. Religious objections to a new technology",
                    "vii. Competition between rival paper mills"],
                   ans, exp)
            for i, (L, ans, exp) in enumerate([
                ("A", "ii. Questions about the origin of an invention", "Đoạn A: theo truyền thống là Cai Lun, NHƯNG khảo cổ cho thấy giấy có từ trước → nghi vấn về nguồn gốc."),
                ("B", "v. The slow journey westward", "Đoạn B: kỹ thuật ở Đông Á 'hàng trăm năm', rồi lan sang Trung Á và thế giới Hồi giáo → hành trình chậm về phía tây."),
                ("C", "i. A cheaper material changes access to knowledge", "Đoạn C: rẻ hơn da thuộc → tài liệu viết phổ biến hơn, thư viện phát triển."),
                ("D", "iii. Machinery increases production but costs stay high", "Đoạn D: máy dùng sức nước tăng sản lượng, 'Even so' giấy vẫn đắt vì vải vụn khan hiếm."),
                ("E", "iv. A new raw material makes mass production possible", "Đoạn E: bột gỗ dồi dào → sản xuất quy mô công nghiệp."),
            ])
        ],
    },
    {
        "id": "ielts_r_completion", "exam": "IELTS", "skill": "reading", "title": "Sentence Completion — Sleep and Memory",
        "level": "Band 6–7", "paragraphs": [_PASSAGE_SLEEP],
        "instructions": "Complete the sentences below. Choose NO MORE THAN TWO WORDS from the passage for each answer.",
        "items": [
            gap("rc1", "New information is initially kept in a part of the brain known as the ______.", ["hippocampus"],
                "'first stored in a brain region called the hippocampus'."),
            gap("rc2", "The hippocampus serves as a ______ for new memories.", ["holding area"],
                "'which acts as a temporary holding area' — 'temporary holding area' là 3 từ; 'holding area' (2 từ) mới đúng giới hạn. Đây là bẫy giới hạn số từ!"),
            gap("rc3", "During deep sleep, the brain seems to ______ recent experiences.", ["replay"],
                "'the brain appears to replay recent experiences' (appears = seems)."),
            gap("rc4", "Memories may be moved to the ______ for long-term storage.", ["cortex"],
                "'transfer memories to the cortex'."),
            gap("rc5", "Sleep may also help people identify ______ in what they have learned.", ["hidden patterns", "patterns"],
                "'notice hidden patterns' (notice ≈ identify)."),
        ],
    },
    # ---------------------------------------------------------------- WRITING
    {
        "id": "ielts_w_task2_edu", "exam": "IELTS", "skill": "writing", "title": "Task 2 — Should university be free?",
        "level": "Band 6–8", "paragraphs": [],
        "instructions": "Spend about 40 minutes. Write at least 250 words. AI sẽ ước lượng band theo 4 tiêu chí (chỉ mang tính tham khảo).",
        "items": [
            open_q("wt2", "Some people believe that university education should be free for all students. Others think that students should pay for their own studies. Discuss both views and give your own opinion.",
                   kind="ielts_task2", min_words=250),
        ],
    },
    {
        "id": "ielts_w_task1_table", "exam": "IELTS", "skill": "writing", "title": "Task 1 — Describe a table (internet use)",
        "level": "Band 6–8", "paragraphs": [],
        "instructions": "Spend about 20 minutes. Write at least 150 words. Viết overview rõ ràng, so sánh số liệu, KHÔNG nêu ý kiến cá nhân.",
        "items": [
            dict(open_q("wt1", "The table shows the percentage of people in three age groups who used the internet daily in a European country in 2010, 2015 and 2020. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.",
                        kind="ielts_task1", min_words=150),
                 table={"title": "Daily internet use by age group (%) — hypothetical data", "columns": ["Age group", "2010", "2015", "2020"],
                        "rows": [["16–24", "78", "90", "97"], ["25–54", "55", "74", "89"], ["55–74", "18", "35", "61"]]}),
        ],
    },
    {
        "id": "ielts_w_paraphrase", "exam": "IELTS", "skill": "writing", "title": "Paraphrasing drill — viết lại câu đề bài",
        "level": "Band 6–7", "paragraphs": [],
        "instructions": "Viết lại mỗi câu bằng từ ngữ/cấu trúc khác nhưng GIỮ NGUYÊN nghĩa — kỹ năng bắt buộc cho câu mở bài Task 1 & 2. Thử tự viết trước, rồi mới xem bài mẫu.",
        "items": [
            open_q("wp1", "Paraphrase: \"Many young people today spend too much time on social media.\"", kind="paraphrase",
                   sample="A large number of today's young people devote an excessive amount of time to social networking platforms."),
            open_q("wp2", "Paraphrase: \"The number of cars in cities has increased dramatically.\"", kind="paraphrase",
                   sample="There has been a sharp rise in the volume of vehicles in urban areas."),
            open_q("wp3", "Paraphrase: \"Governments should invest more money in public transport.\"", kind="paraphrase",
                   sample="Greater public funding ought to be allocated to mass transit systems."),
            open_q("wp4", "Paraphrase: \"Some people think that children should learn a foreign language at primary school.\"", kind="paraphrase",
                   sample="It is argued by some that foreign language education should begin in the early years of schooling."),
        ],
    },
    # ---------------------------------------------------------------- VOCAB & GRAMMAR
    {
        "id": "ielts_v_wordform", "exam": "IELTS", "skill": "vocab", "title": "Word form — dạng đúng của từ",
        "level": "Band 6–7", "paragraphs": [],
        "instructions": "Điền dạng đúng của từ trong ngoặc. Lỗi word form là một trong những lỗi làm tụt band Lexical Resource phổ biến nhất.",
        "items": [
            gap("vf1", "The government has introduced new measures to reduce air ______. (pollute)", ["pollution"], "Sau tính từ/danh từ 'air' cần danh từ: pollution."),
            gap("vf2", "Regular exercise is ______ for both physical and mental health. (benefit)", ["beneficial"], "Sau 'is' cần tính từ: beneficial (be beneficial for/to)."),
            gap("vf3", "There has been a ______ increase in online shopping. (significance)", ["significant"], "Trước danh từ 'increase' cần tính từ: significant."),
            gap("vf4", "Many young people are delaying marriage because of the high ______ of living. (cost)", ["cost"], "Cụm cố định: the cost of living (chi phí sinh hoạt). Bẫy: nhiều bạn viết 'costs'."),
            gap("vf5", "The ______ of renewable energy has become a global priority. (develop)", ["development"], "Sau 'The' và trước 'of' cần danh từ: development."),
            gap("vf6", "Children should be taught to think ______. (critic)", ["critically"], "Bổ nghĩa cho động từ 'think' cần trạng từ: critically."),
            gap("vf7", "The policy had an ______ effect on small businesses. (expect)", ["unexpected"], "Cần tính từ, và theo nghĩa thường gặp: unexpected (không lường trước)."),
            gap("vf8", "Tourism can ______ local economies. (strong)", ["strengthen"], "Sau 'can' cần động từ: strengthen."),
        ],
    },
    {
        "id": "ielts_v_colloc", "exam": "IELTS", "skill": "vocab", "title": "Collocations — kết hợp từ tự nhiên",
        "level": "Band 6.5–7.5", "paragraphs": [],
        "instructions": "Chọn từ kết hợp tự nhiên nhất. Collocation đúng giúp bài viết 'nghe như người bản ngữ'.",
        "items": [
            choice("vc1", "Governments must take ______ to tackle climate change.", ["A. action", "B. work", "C. job", "D. doing"], "A",
                   "Collocation cố định: take action.", {"A": "✓ take action", "B": "'take work' không tự nhiên", "C": "sai", "D": "sai"}),
            choice("vc2", "Many students ______ a heavy price for poor time management.", ["A. pay", "B. give", "C. spend", "D. make"], "A",
                   "Thành ngữ: pay a heavy price (chịu hậu quả nặng nề).", {"A": "✓ pay a heavy price", "B": "sai", "C": "sai", "D": "sai"}),
            choice("vc3", "The new law had a ______ impact on unemployment.", ["A. significant", "B. heavy", "C. strong-minded", "D. tall"], "A",
                   "Collocation: a significant impact.", {"A": "✓", "B": "'heavy impact' ít tự nhiên trong văn học thuật", "C": "sai nghĩa", "D": "sai"}),
            choice("vc4", "Online learning can ______ the gap between urban and rural students.", ["A. bridge", "B. build", "C. cross", "D. jump"], "A",
                   "Collocation: bridge the gap (thu hẹp khoảng cách).", {"A": "✓", "B": "sai", "C": "cross a gap ≠ thu hẹp", "D": "sai"}),
            choice("vc5", "Smoking ______ a serious threat to public health.", ["A. poses", "B. makes", "C. does", "D. puts"], "A",
                   "Collocation: pose a threat.", {"A": "✓", "B": "sai", "C": "sai", "D": "sai"}),
            choice("vc6", "Parents should ______ a good example for their children.", ["A. set", "B. make", "C. do", "D. give"], "A",
                   "Collocation: set an example.", {"A": "✓", "B": "sai", "C": "sai", "D": "'give an example' = đưa ví dụ, khác nghĩa"}),
        ],
    },
    {
        "id": "ielts_r_summary", "exam": "IELTS", "skill": "reading", "title": "Summary Completion — The Return of the Wolves",
        "level": "Band 6.5–7.5", "paragraphs": _PASSAGE_WOLVES,
        "instructions": "Complete the summary below. Choose NO MORE THAN TWO WORDS from the passage for each answer.",
        "items": [
            gap("rs1", "Wolves were reintroduced to Yellowstone in ______ after being absent for about seventy years. (ONE WORD)", ["1995"],
                "Đoạn A: 'In 1995… wolves were released'."),
            gap("rs2", "Without wolves, large numbers of ______ had grazed heavily on young trees. (ONE WORD)", ["elk"],
                "Đoạn B: 'elk populations had grown large and grazed heavily'."),
            gap("rs3", "Some researchers believed the wolves created a 'landscape of ______', changing where elk fed. (ONE WORD)", ["fear"],
                "Đoạn C: 'a so-called landscape of fear'."),
            gap("rs4", "This chain of effects is known as a trophic ______. (ONE WORD)", ["cascade"],
                "Đoạn C: 'a trophic cascade'."),
            gap("rs5", "Later studies suggested that recovery was slower and more ______ than first reported. (ONE WORD)", ["uneven"],
                "Đoạn D: 'slower and more uneven'."),
            choice("rs6", "The passage suggests that hunting by humans also affected elk numbers.", TFNG, "TRUE",
                   "Đoạn D: 'human hunting' được nêu là một trong các yếu tố khác làm giảm số lượng nai."),
        ],
    },
    {
        "id": "ielts_w_task2_problem", "exam": "IELTS", "skill": "writing", "title": "Task 2 — Problem & Solution (traffic congestion)",
        "level": "Band 6–8", "paragraphs": [],
        "instructions": "Spend about 40 minutes. Write at least 250 words. Dạng Problem–Solution: mỗi đoạn thân bài nêu rõ nguyên nhân/vấn đề và giải pháp tương ứng, có ví dụ cụ thể.",
        "items": [
            open_q("wtp1", "In many cities, traffic congestion is becoming a serious problem. What are the causes of this problem, and what measures could be taken to solve it?",
                   kind="ielts_task2", min_words=250),
        ],
    },
    {
        "id": "ielts_w_task1_process", "exam": "IELTS", "skill": "writing", "title": "Task 1 — Describe a process (recycling glass)",
        "level": "Band 6–8", "paragraphs": [],
        "instructions": "Spend about 20 minutes. Write at least 150 words. Với quy trình: nêu số bước trong overview, dùng câu bị động và từ nối trình tự (first, then, after that, finally).",
        "items": [
            dict(open_q("wtpr1", "The table below shows the stages in recycling glass bottles. Summarise the information by selecting and reporting the main features.",
                        kind="ielts_task1", min_words=150),
                 table={"title": "Stages in recycling glass bottles", "columns": ["Stage", "Description"],
                        "rows": [["1", "Used bottles are collected from recycling bins"], ["2", "Bottles are transported to a processing plant"],
                                 ["3", "Glass is sorted by colour and cleaned"], ["4", "Glass is crushed into small pieces called cullet"],
                                 ["5", "Cullet is melted at about 1,500°C"], ["6", "Molten glass is moulded into new bottles"],
                                 ["7", "New bottles are filled and delivered to shops"]]}),
        ],
    },
    {
        "id": "ielts_v_linking", "exam": "IELTS", "skill": "vocab", "title": "Linking words — từ nối cho Coherence & Cohesion",
        "level": "Band 6–7", "paragraphs": [],
        "instructions": "Chọn từ nối đúng quan hệ logic. Dùng từ nối chính xác (không phải nhiều) là chìa khoá của tiêu chí Coherence & Cohesion.",
        "items": [
            choice("vl1", "Public transport is cheap and convenient. ______, many people still prefer to drive.",
                   ["A. Nevertheless", "B. Therefore", "C. Furthermore", "D. For instance"], "A",
                   "Tương phản giữa 'rẻ, tiện' và 'vẫn thích lái xe'.", {"A": "✓ tương phản", "B": "nhân quả", "C": "bổ sung", "D": "ví dụ"}),
            choice("vl2", "Many cities have introduced bike lanes. ______, Copenhagen has built an extensive network of protected cycle paths.",
                   ["A. For example", "B. However", "C. As a result", "D. In contrast"], "A",
                   "Câu sau là ví dụ cụ thể cho câu trước.", {"A": "✓ ví dụ", "B": "tương phản", "C": "kết quả", "D": "đối lập"}),
            choice("vl3", "Fuel prices rose sharply. ______, demand for electric cars increased.",
                   ["A. Consequently", "B. Although", "C. Similarly", "D. Meanwhile"], "A",
                   "Quan hệ nhân quả.", {"A": "✓ kết quả", "B": "'Although' cần mệnh đề phụ, sai cấu trúc", "C": "tương tự", "D": "song song thời gian"}),
            choice("vl4", "______ some people believe exams are the fairest way to assess students, others argue that coursework is more accurate.",
                   ["A. While", "B. Because", "C. Moreover", "D. Thus"], "A",
                   "'While' nối hai mệnh đề đối lập trong cùng một câu.", {"A": "✓", "B": "nhân quả, sai nghĩa", "C": "trạng từ, không nối mệnh đề", "D": "kết quả"}),
            choice("vl5", "Online learning saves travel time. ______, it allows students to study at their own pace.",
                   ["A. In addition", "B. On the other hand", "C. Instead", "D. Otherwise"], "A",
                   "Bổ sung thêm một lợi ích.", {"A": "✓ bổ sung", "B": "đối lập", "C": "thay thế", "D": "điều kiện ngược"}),
            choice("vl6", "Governments should invest in renewable energy; ______, they risk falling behind other nations.",
                   ["A. otherwise", "B. similarly", "C. for instance", "D. in other words"], "A",
                   "'otherwise' = nếu không thì.", {"A": "✓", "B": "tương tự", "C": "ví dụ", "D": "diễn đạt lại"}),
        ],
    },
]


# =============================================================================
# BÀI ĐỌC MẪU (seed) — viết sẵn, không tra cứu nguồn trực tiếp
# =============================================================================
SEED_ARTICLES: List[Dict[str, Any]] = [
    {
        "id": "art_sat_forest", "exam": "SAT", "topic": "science", "origin": "seed", "level": "Hard", "reading_minutes": 4,
        "title": "Do Trees Really Talk? The Debate Over the \"Wood Wide Web\"",
        "paragraphs": [
            "Beneath almost every forest lies a dense web of fungal threads. Many of these fungi, called mycorrhizal fungi, form partnerships with tree roots: the fungi help trees absorb water and minerals such as phosphorus, and in return the trees supply the fungi with sugars produced by photosynthesis. This exchange is not in doubt. Biologists have documented it for well over a century, and it is thought to involve the large majority of land plants.",
            "What has become controversial is a more ambitious idea. Beginning in the 1990s, experiments using carbon isotopes suggested that carbon could pass from one tree to another through shared fungal networks. Some researchers proposed that large \"mother trees\" might use these networks to nourish young seedlings, and that trees could even send chemical warnings to their neighbors when attacked by insects. Popular books and documentaries embraced the image of a cooperative \"wood wide web,\" in which forests behave less like collections of competitors and more like communities.",
            "In recent years, however, a number of scientists have urged caution. A widely discussed 2023 review examined the field studies behind three popular claims—that shared networks are widespread in forests, that they transfer meaningful amounts of resources to seedlings, and that mature trees preferentially help their own offspring. The reviewers concluded that the evidence for each claim was weaker than often presented. In many studies, they argued, it was difficult to rule out other pathways: carbon might travel through the soil itself rather than through fungal threads, and the amounts transferred were frequently too small to affect a seedling's survival.",
            "Defenders of the network research respond that absence of strong evidence is not evidence of absence. Forest soils are extraordinarily difficult to study without disturbing them, and new techniques may yet reveal effects that earlier methods missed. Most researchers on both sides agree on one point: mycorrhizal fungi matter enormously to forest health, even if the more dramatic stories about trees \"talking\" outran the data.",
            "The debate offers a lesson that extends beyond ecology. When an appealing scientific idea spreads quickly through popular culture, the nuance of the original findings can be lost. Careful readers, whether scientists or students, do well to ask not only what a study found, but how confidently its results can be interpreted.",
        ],
        "glossary": [{"word": "mycorrhizal", "meaning": "(thuộc) nấm rễ cộng sinh"}, {"word": "isotope", "meaning": "đồng vị"},
                     {"word": "preferentially", "meaning": "một cách ưu tiên"}, {"word": "nuance", "meaning": "sắc thái tinh tế"},
                     {"word": "outrun", "meaning": "vượt quá, đi xa hơn"}],
        "questions": [
            choice("af1", "Which choice best states the main purpose of the article?",
                   ["A. To distinguish a well-established finding about forest fungi from more contested claims built upon it",
                    "B. To prove that trees deliberately communicate warnings to one another",
                    "C. To argue that mycorrhizal fungi are harmful to young seedlings",
                    "D. To describe the history of documentary films about forests"], "A",
                   "Bài phân biệt: (1) trao đổi nấm–cây là chắc chắn; (2) các tuyên bố về 'mạng lưới chia sẻ', 'cây mẹ' thì đang tranh cãi.",
                   {"A": "✓", "B": "Bài cho thấy bằng chứng cho ý này còn yếu.", "C": "Ngược: nấm rất quan trọng cho sức khoẻ rừng.", "D": "Phim tài liệu chỉ là chi tiết phụ."}),
            choice("af2", "As used in paragraph 4, \"outran\" most nearly means",
                   ["A. went beyond", "B. escaped from", "C. competed with", "D. moved faster than"], "A",
                   "'dramatic stories… outran the data' = câu chuyện đi XA HƠN những gì dữ liệu chứng minh.",
                   {"A": "✓", "B": "Nghĩa đen 'chạy trốn' — không hợp.", "C": "Không có sự cạnh tranh.", "D": "Bẫy nghĩa đen về tốc độ."}),
            choice("af3", "According to paragraph 3, one reason the 2023 review questioned earlier findings was that",
                   ["A. carbon might have moved through the soil rather than through fungal threads.",
                    "B. mycorrhizal fungi do not form partnerships with tree roots.",
                    "C. seedlings in the studies were too large to measure accurately.",
                    "D. the researchers had used too many different tree species."], "A",
                   "'carbon might travel through the soil itself rather than through fungal threads'.",
                   {"A": "✓", "B": "Mâu thuẫn đoạn 1.", "C": "Không được nhắc.", "D": "Không được nhắc."}),
            open_q("af4", "In 2–3 sentences, explain the difference between what scientists agree on and what they still debate, according to the article.", kind="short"),
            open_q("af5", "Some people argue that popular science books and documentaries should simplify research to make it exciting, even if some accuracy is lost. To what extent do you agree or disagree? (IELTS Task 2 style — viết 250+ từ)", kind="opinion", min_words=250),
        ],
    },
    {
        "id": "art_sat_narrator", "exam": "SAT", "topic": "literature", "origin": "seed", "level": "Medium", "reading_minutes": 4,
        "title": "Why Readers Love Narrators They Cannot Trust",
        "paragraphs": [
            "Most stories ask readers to accept a simple bargain: the narrator tells us what happened, and we believe it. Some of literature's most memorable works, however, deliberately break that bargain. Their narrators are unreliable—mistaken, self-deceiving, or openly dishonest—and much of the pleasure of reading them lies in noticing the gap between what the narrator says and what is actually going on.",
            "Edgar Allan Poe's 1843 story \"The Tell-Tale Heart\" offers a famous early example. Its narrator insists again and again that he is not mad, pointing to the calm and careful way he planned a crime as proof of his sanity. Yet the more he protests, the less convincing he becomes. Readers quickly realize that the narrator's own words are the strongest evidence against him.",
            "Other unreliable narrators are subtler. In Kazuo Ishiguro's 1989 novel The Remains of the Day, an aging English butler named Stevens recalls decades of loyal service. He speaks with great formality and rarely admits to strong feelings. Only gradually do readers sense what Stevens cannot bring himself to say directly: that his devotion to duty may have cost him a chance at love, and that the employer he served so faithfully held views Stevens prefers not to examine.",
            "Why are such narrators so compelling? One answer is that they turn reading into an active process. Instead of simply receiving information, readers must weigh each statement, notice contradictions, and infer what lies beneath the surface. In this sense, an unreliable narrator trains exactly the skills that careful reading requires: attention to word choice, tone, and evidence.",
            "Unreliable narrators also reflect something true about people. Few of us describe our own lives with perfect objectivity; we emphasize some details, omit others, and tell ourselves flattering stories. By exposing the distance between a narrator's account and reality, these works invite readers to consider how often that distance exists in their own lives.",
        ],
        "glossary": [{"word": "unreliable", "meaning": "không đáng tin cậy"}, {"word": "self-deceiving", "meaning": "tự lừa dối bản thân"},
                     {"word": "protest", "meaning": "khăng khăng phản đối, quả quyết"}, {"word": "compelling", "meaning": "hấp dẫn, lôi cuốn"},
                     {"word": "objectivity", "meaning": "tính khách quan"}],
        "questions": [
            choice("an1", "Which choice best describes the function of paragraph 2 in the article as a whole?",
                   ["A. It provides an example of a narrator whose own statements undermine his claims.",
                    "B. It argues that Poe was the first author to use an unreliable narrator.",
                    "C. It summarizes the plot of a novel discussed later in the article.",
                    "D. It explains why readers dislike narrators who lie."], "A",
                   "Đoạn 2 là ví dụ minh hoạ: người kể càng khẳng định mình tỉnh táo càng kém thuyết phục.",
                   {"A": "✓", "B": "'famous early example' ≠ 'the first'.", "C": "Truyện Poe không được bàn lại sau đó.", "D": "Bài nói người đọc THÍCH những người kể này."}),
            choice("an2", "Based on paragraph 3, what can most reasonably be inferred about Stevens?",
                   ["A. He avoids directly acknowledging painful truths about his own life.",
                    "B. He openly regrets the years he spent as a butler.",
                    "C. He deliberately lies to harm the people around him.",
                    "D. He strongly criticizes the views of his former employer."], "A",
                   "'what Stevens cannot bring himself to say directly', 'prefers not to examine' → né tránh sự thật.",
                   {"A": "✓", "B": "Ông KHÔNG nói thẳng (rarely admits strong feelings).", "C": "Ông tự lừa mình, không phải cố ý hại người.", "D": "Ông né tránh việc xem xét quan điểm đó."}),
            choice("an3", "As used in paragraph 4, \"weigh\" most nearly means",
                   ["A. evaluate", "B. lift", "C. burden", "D. measure physically"], "A",
                   "'weigh each statement' = cân nhắc, đánh giá.",
                   {"A": "✓", "B": "Nghĩa đen.", "C": "Sai nghĩa.", "D": "Nghĩa đen."}),
            open_q("an4", "According to the article, how does an unreliable narrator train careful reading skills? Answer in 2–3 sentences.", kind="short"),
            open_q("an5", "Some people believe that reading fiction is a waste of time compared with reading factual books. To what extent do you agree or disagree? (IELTS Task 2 style — viết 250+ từ)", kind="opinion", min_words=250),
        ],
    },
    {
        "id": "art_sat_nudge", "exam": "SAT", "topic": "economics", "origin": "seed", "level": "Medium", "reading_minutes": 4,
        "title": "Nudges: How Small Design Choices Shape Big Decisions",
        "paragraphs": [
            "Traditional economic models often assume that people make choices by carefully comparing costs and benefits. Behavioral economists have pointed out that real decisions are frequently shaped by details that, in theory, should not matter at all: the order in which options appear, the wording of a question, or which option is selected automatically if a person does nothing.",
            "In their 2008 book Nudge, economist Richard Thaler and legal scholar Cass Sunstein argued that such details could be designed deliberately to help people make better choices without restricting their freedom. They called this approach \"libertarian paternalism\": a nudge steers people in a particular direction, but anyone who prefers a different option remains free to choose it.",
            "The most cited example involves retirement savings. When employees must actively sign up for a workplace savings plan, many never get around to doing so. When companies instead enroll workers automatically, while allowing them to opt out, participation rises sharply. The financial incentives are identical in both cases; only the default has changed. Thaler later received the 2017 Nobel Memorial Prize in Economic Sciences, in part for this line of research.",
            "Governments have since created \"nudge units\" to test similar ideas, from reminder letters that encourage people to pay taxes on time to redesigned forms that make healthy or energy-saving options easier to select. Some of these interventions have produced measurable results at very low cost.",
            "Nudges have critics, however. Some argue that steering people's choices, even gently, is a form of manipulation, especially when people do not realize they are being nudged. Others question how large the effects really are: recent analyses suggest that some well-known nudge studies reported larger effects than later research could confirm, and that the average effect of many nudges may be modest. The debate has pushed researchers to test nudges more rigorously before recommending them on a large scale.",
        ],
        "glossary": [{"word": "default", "meaning": "lựa chọn mặc định"}, {"word": "paternalism", "meaning": "chủ nghĩa gia trưởng (quyết định thay người khác 'vì lợi ích của họ')"},
                     {"word": "opt out", "meaning": "chủ động rút ra, từ chối tham gia"}, {"word": "intervention", "meaning": "biện pháp can thiệp"},
                     {"word": "rigorously", "meaning": "một cách chặt chẽ, nghiêm ngặt"}],
        "questions": [
            choice("ng1", "Which choice best describes the role of the retirement savings example in paragraph 3?",
                   ["A. It shows that changing a default option can alter behavior even when financial incentives stay the same.",
                    "B. It proves that employees prefer not to save for retirement.",
                    "C. It shows that higher financial rewards are the most effective way to change behavior.",
                    "D. It explains why Thaler and Sunstein disagreed about libertarian paternalism."], "A",
                   "'The financial incentives are identical… only the default has changed' — điểm mấu chốt của ví dụ.",
                   {"A": "✓", "B": "Nhiều người tham gia khi được đăng ký tự động — không chứng minh họ không muốn tiết kiệm.", "C": "Ngược: lợi ích tài chính không đổi.", "D": "Không có bất đồng giữa hai tác giả."}),
            choice("ng2", "Based on paragraph 5, the critics described in the article would most likely agree that",
                   ["A. claims about the effectiveness of nudges should be examined carefully.",
                    "B. nudges should be banned in all circumstances.",
                    "C. people always notice when they are being nudged.",
                    "D. nudges have no measurable effect on behavior."], "A",
                   "Phê bình: vấn đề thao túng + hiệu quả có thể bị phóng đại → cần kiểm chứng kỹ hơn.",
                   {"A": "✓", "B": "Quá cực đoan.", "C": "Ngược: lo ngại người ta KHÔNG nhận ra.", "D": "Quá cực đoan: 'may be modest' ≠ không có tác dụng."}),
            choice("ng3", "As used in paragraph 5, \"modest\" most nearly means",
                   ["A. fairly small", "B. humble", "C. polite", "D. inexpensive"], "A",
                   "'the average effect… may be modest' = khá nhỏ.",
                   {"A": "✓", "B": "Nghĩa dùng cho người (khiêm tốn).", "C": "Sai.", "D": "Bẫy: bài có nói 'low cost' ở đoạn 4 nhưng không phải nghĩa này."}),
            open_q("ng4", "Explain in 2–3 sentences why automatic enrollment is called a \"nudge\" rather than a rule.", kind="short"),
            open_q("ng5", "Some people think governments should use nudges to encourage healthier behaviour. Others believe this is an unacceptable form of manipulation. Discuss both views and give your opinion. (IELTS Task 2 style — viết 250+ từ)", kind="opinion", min_words=250),
        ],
    },
    {
        "id": "art_ielts_4day", "exam": "IELTS", "topic": "work", "origin": "seed", "level": "Band 6.5–7.5", "reading_minutes": 5,
        "title": "Is the Four-Day Week the Future of Work?",
        "paragraphs": [
            "For most of the twentieth century, the five-day, forty-hour working week was regarded as a fixed feature of modern life. In recent years, however, a growing number of employers have experimented with a shorter week, typically offering staff four days of work for the same pay, provided that productivity is maintained.",
            "One of the largest experiments took place in the United Kingdom in 2022, when around sixty companies, ranging from small marketing agencies to manufacturers, reduced their employees' hours for six months. At the end of the trial, the great majority of the participating firms chose to continue with the shorter week, and several made the change permanent.",
            "Supporters argue that the benefits extend well beyond employee happiness. Workers in such trials frequently report less stress and fatigue, and some employers have found it easier to recruit and keep staff. Advocates also suggest that a shorter week encourages people to work more efficiently, cutting unnecessary meetings and distractions.",
            "Critics are less convinced. They point out that the companies taking part in voluntary trials are likely to be those most confident that the model will suit them, so their results may not apply to the economy as a whole. Industries such as healthcare, hospitality and transport, which must provide services every day, cannot simply close for an extra day, and may need to hire more staff to maintain the same level of service.",
            "There are also questions about how long the benefits last. Some researchers suspect that the initial enthusiasm of a trial may fade once the shorter week becomes routine. Long-term studies, they argue, are needed before governments consider changing employment laws.",
            "For now, the four-day week remains an option chosen by individual organisations rather than a national standard. Whether it spreads further may depend less on ideology than on careful evidence about which kinds of work it suits.",
        ],
        "glossary": [{"word": "productivity", "meaning": "năng suất"}, {"word": "fatigue", "meaning": "sự mệt mỏi"},
                     {"word": "recruit", "meaning": "tuyển dụng"}, {"word": "hospitality", "meaning": "ngành dịch vụ khách sạn – nhà hàng"},
                     {"word": "ideology", "meaning": "hệ tư tưởng"}],
        "questions": [
            choice("fd1", "In the four-day week trials described, employees usually received less pay.", TFNG, "FALSE",
                   "Đoạn A: 'four days of work for the same pay' → mâu thuẫn."),
            choice("fd2", "Most companies in the 2022 UK trial decided to keep the shorter week after it ended.", TFNG, "TRUE",
                   "Đoạn B: 'the great majority… chose to continue'."),
            choice("fd3", "Manufacturing companies reported the largest gains in productivity.", TFNG, "NOT GIVEN",
                   "Bài có nhắc nhà sản xuất tham gia nhưng không so sánh mức tăng năng suất giữa các ngành."),
            choice("fd4", "Critics believe the results of voluntary trials may not represent all businesses.", TFNG, "TRUE",
                   "Đoạn D: doanh nghiệp tự nguyện là những nơi tự tin nhất → kết quả có thể không áp dụng cho toàn nền kinh tế."),
            gap("fd5", "Some researchers think that the early ______ of a trial may not last. (ONE WORD)", ["enthusiasm"],
                "Đoạn E: 'the initial enthusiasm of a trial may fade' (initial = early, fade = not last)."),
            gap("fd6", "Services such as healthcare may need to ______ to keep the same level of service. (THREE WORDS)", ["hire more staff"],
                "Đoạn D: 'may need to hire more staff'."),
            open_q("fd7", "Some people believe a four-day working week would benefit both employees and employers. Others think it is unrealistic for many industries. Discuss both views and give your own opinion.", kind="ielts_task2", min_words=250),
        ],
    },
    {
        "id": "art_ielts_microplastics", "exam": "IELTS", "topic": "environment", "origin": "seed", "level": "Band 6–7", "reading_minutes": 4,
        "title": "Microplastics: A Small Problem with a Global Reach",
        "paragraphs": [
            "Microplastics are pieces of plastic smaller than five millimetres. Some are manufactured at this size, such as the tiny beads once common in cosmetic products, while most form when larger items, including bottles, bags and synthetic clothing, gradually break down.",
            "Over the past two decades, scientists have detected microplastics almost everywhere they have looked: in deep ocean sediments, in remote mountain lakes, in Arctic sea ice and in drinking water. More recently, researchers have reported finding them in human blood and other tissues.",
            "Because they are so widespread, microplastics are extremely difficult to remove from the environment. Unlike a single oil spill, they cannot be cleaned up in one place. For this reason, many experts argue that the most effective strategy is to reduce the amount of plastic entering the environment in the first place.",
            "The effects of microplastics on human health are not yet well understood. Laboratory experiments have shown that high concentrations can harm some marine organisms, but scientists stress that it is too early to say what levels found in people mean for human health. Measuring such small particles accurately is itself a scientific challenge.",
            "Several countries have already banned microbeads in rinse-off cosmetics, and some are considering rules on filters for washing machines, which could capture fibres released from synthetic clothing. Such measures, however, address only part of the problem.",
        ],
        "glossary": [{"word": "synthetic", "meaning": "tổng hợp, nhân tạo"}, {"word": "sediment", "meaning": "trầm tích"},
                     {"word": "concentration", "meaning": "nồng độ"}, {"word": "organism", "meaning": "sinh vật"}],
        "questions": [
            choice("mp1", "Most microplastics are originally manufactured at a very small size.", TFNG, "FALSE",
                   "Đoạn A: phần lớn hình thành khi vật lớn bị vỡ ra ('most form when larger items… break down')."),
            choice("mp2", "Microplastics have been found in Arctic sea ice.", TFNG, "TRUE", "Đoạn B nhắc trực tiếp."),
            choice("mp3", "Scientists have confirmed that microplastics cause serious illness in humans.", TFNG, "FALSE",
                   "Đoạn D: 'too early to say' → mâu thuẫn với 'confirmed'."),
            choice("mp4", "Washing machine filters are already required by law in most countries.", TFNG, "NOT GIVEN",
                   "Đoạn E chỉ nói 'some are considering' — không có thông tin về 'most countries' đã bắt buộc. (Có thể lập luận là FALSE, nhưng bài không nói rõ, nên đáp án là NOT GIVEN.)"),
            gap("mp5", "Many experts believe it is best to reduce the plastic that enters the environment ______. (FOUR WORDS)", ["in the first place"],
                "Đoạn C: 'in the first place'."),
            open_q("mp6", "Plastic pollution is now found in every part of the world. What are the main causes of this problem, and what measures could governments and individuals take to reduce it?", kind="ielts_task2", min_words=250),
        ],
    },
]


# =============================================================================
# API helpers
# =============================================================================
_EXTRA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "practice_articles.json")


def load_extra_articles() -> List[Dict[str, Any]]:
    """Bài đọc AI đã được bạn lưu vĩnh viễn (dán JSON tải về vào api/practice_articles.json)."""
    try:
        with open(_EXTRA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _finalize_container(obj: Dict[str, Any], key: str) -> Dict[str, Any]:
    out = dict(obj)
    out[key] = finalize_items(obj.get(key, []))
    return out


def all_exercises() -> List[Dict[str, Any]]:
    return [_finalize_container(e, "items") for e in SAT_EXERCISES + IELTS_EXERCISES]


def static_articles() -> List[Dict[str, Any]]:
    arts = []
    for a in SEED_ARTICLES + load_extra_articles():
        arts.append(_finalize_container(a, "questions"))
    return arts


def summary(obj: Dict[str, Any]) -> Dict[str, Any]:
    keys = ("id", "exam", "topic", "skill", "title", "level", "origin", "reading_minutes", "created_at")
    s = {k: obj[k] for k in keys if k in obj}
    s["count"] = len(obj.get("items") or obj.get("questions") or [])
    return s
