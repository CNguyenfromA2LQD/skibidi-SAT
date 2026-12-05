"""
Kho từ vựng theo chủ đề cho SAT và IELTS.
Mỗi mục: (word, part_of_speech, nghĩa tiếng Việt, English definition, example, [synonyms / collocations])
- SAT: tập trung từ học thuật hay xuất hiện ở Words in Context & các đoạn văn theo chủ đề.
- IELTS: tập trung collocation dùng được ngay trong Writing Task 2 / Speaking.
Muốn thêm từ: dùng tab Admin → Từ vựng trên web (AI soạn nghĩa, admin duyệt), hoặc thêm 1 tuple vào đúng chủ đề.
Từ admin đã duyệt nằm trong api/custom_vocab.json (được commit tự động nếu đã cấu hình GitHub)
và trong DB (để hiện ngay, trước khi Vercel deploy xong).
"""
import json
import os
from typing import Any, Dict, List, Optional

CUSTOM_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_vocab.json")

TOPICS: List[Dict[str, Any]] = [
    # ============================== SAT ==============================
    {
        "id": "sat_science", "exam": "SAT", "icon": "🔬",
        "name_vi": "Khoa học tự nhiên", "name_en": "Natural Science",
        "words": [
            ("hypothesis", "n", "giả thuyết", "a proposed explanation that can be tested", "The researchers designed an experiment to test the hypothesis that the plant's leaves respond to touch.", ["conjecture", "proposition"]),
            ("empirical", "adj", "dựa trên thực nghiệm, quan sát", "based on observation or experiment rather than theory", "The theory was elegant, but it lacked empirical support.", ["observed", "experimental"]),
            ("corroborate", "v", "củng cố, xác nhận (bằng bằng chứng mới)", "to confirm or support with additional evidence", "Data from a second telescope corroborated the discovery.", ["confirm", "substantiate"]),
            ("anomaly", "n", "điều bất thường", "something that deviates from what is expected", "The unexpected temperature reading was at first dismissed as an anomaly.", ["irregularity", "aberration"]),
            ("resilient", "adj", "có khả năng phục hồi", "able to recover quickly from damage or difficulty", "Some coral species proved surprisingly resilient to warming waters.", ["hardy", "adaptable"]),
            ("dormant", "adj", "ngủ, tạm ngừng hoạt động", "temporarily inactive but able to become active again", "The seeds can remain dormant in the soil for decades.", ["inactive", "latent"]),
            ("symbiosis", "n", "quan hệ cộng sinh", "a close relationship between two different species, often benefiting both", "The symbiosis between fungi and tree roots helps both organisms obtain nutrients.", ["mutualism", "partnership"]),
            ("catalyst", "n", "chất xúc tác; tác nhân thúc đẩy", "a substance that speeds up a reaction without being used up; something that causes change", "Enzymes act as catalysts in nearly every biological process.", ["stimulus", "trigger"]),
            ("proliferate", "v", "sinh sôi, tăng nhanh", "to increase rapidly in number", "Algae proliferated after fertilizer ran off into the lake.", ["multiply", "spread"]),
            ("deplete", "v", "làm cạn kiệt", "to use up a supply of something", "Overfishing has depleted cod populations in the North Atlantic.", ["exhaust", "drain"]),
            ("inert", "adj", "trơ (không phản ứng hóa học)", "not chemically reactive", "Helium is an inert gas that rarely forms compounds.", ["unreactive", "inactive"]),
            ("extrapolate", "v", "ngoại suy", "to estimate unknown values by extending known data or trends", "Scientists extrapolated from current trends to project future sea levels.", ["project", "infer"]),
            ("replicate", "v", "lặp lại (thí nghiệm)", "to repeat an experiment to check whether the results are the same", "Other laboratories were unable to replicate the original findings.", ["reproduce", "duplicate"]),
            ("negligible", "adj", "không đáng kể", "so small as to be unimportant", "The amount of carbon transferred was negligible compared with what the tree produced.", ["insignificant", "trivial"]),
            ("adaptation", "n", "sự thích nghi; đặc điểm thích nghi", "a trait that helps an organism survive in its environment", "The camel's ability to conserve water is a remarkable adaptation to desert life.", ["adjustment"]),
            ("mitigate", "v", "giảm nhẹ", "to make something less severe or harmful", "Planting trees can mitigate the effects of urban heat.", ["alleviate", "lessen"]),
            ("ubiquitous", "adj", "có mặt khắp nơi", "found everywhere", "Microplastics are now ubiquitous, appearing even in Arctic ice.", ["pervasive", "omnipresent"]),
            ("sparse", "adj", "thưa thớt, ít ỏi", "thinly scattered; small in amount", "Because the fossil record is sparse, the timeline remains uncertain.", ["scant", "meager"]),
        ],
    },
    {
        "id": "sat_literature", "exam": "SAT", "icon": "📖",
        "name_vi": "Văn học", "name_en": "Literature",
        "words": [
            ("ostentatious", "adj", "phô trương, khoe mẽ", "designed to impress through showy display", "Her ostentatious jewelry drew stares from every corner of the ballroom.", ["showy", "flamboyant"]),
            ("austere", "adj", "giản dị, khắc khổ; nghiêm khắc", "severely simple; strict in manner", "The austere room held only a bed, a chair, and a single candle.", ["stark", "spartan"]),
            ("wistful", "adj", "bâng khuâng, luyến tiếc", "having a gentle, slightly sad longing", "He gave a wistful glance at the house where he had grown up.", ["nostalgic", "yearning"]),
            ("sardonic", "adj", "mỉa mai, châm biếm cay độc", "grimly mocking or cynical", "She answered his compliment with a sardonic smile.", ["mocking", "sarcastic"]),
            ("melancholy", "n/adj", "nỗi u sầu; u sầu", "a deep, lasting sadness", "A quiet melancholy settled over the village after the harvest failed.", ["sorrow", "gloom"]),
            ("ambivalent", "adj", "có cảm xúc lẫn lộn, mâu thuẫn", "having mixed or contradictory feelings", "The narrator is ambivalent about leaving home: eager for adventure, yet afraid of losing everything familiar.", ["conflicted", "torn"]),
            ("benevolent", "adj", "nhân từ, tốt bụng", "kind and generous", "The benevolent stranger paid for the children's schooling without revealing his name.", ["charitable", "kindly"]),
            ("disdain", "n/v", "sự khinh thường; coi thường", "the feeling that someone or something is unworthy of respect", "The duchess regarded the newcomers with open disdain.", ["contempt", "scorn"]),
            ("reticent", "adj", "kín đáo, ít nói", "not revealing one's thoughts or feelings readily", "Usually reticent, Thomas surprised everyone by speaking at length about his travels.", ["reserved", "taciturn"]),
            ("poignant", "adj", "xúc động, thấm thía", "evoking a keen sense of sadness or regret", "The letter's final line is especially poignant.", ["moving", "touching"]),
            ("irony", "n", "sự trớ trêu, mỉa mai", "a contrast between what is expected and what actually happens or is meant", "The irony is that the village's greatest secret was its claim to have none.", ["paradox", "incongruity"]),
            ("foreshadow", "v", "báo trước, gợi điềm", "to hint at a future event in a story", "The gathering storm in the first chapter foreshadows the tragedy to come.", ["presage", "prefigure"]),
            ("juxtapose", "v", "đặt cạnh nhau để đối chiếu", "to place two things close together to highlight contrast", "The poet juxtaposes images of spring with memories of loss.", ["contrast", "set side by side"]),
            ("candid", "adj", "thẳng thắn, chân thật", "truthful and straightforward", "In a candid letter, she admitted that she had never wanted the inheritance.", ["frank", "forthright"]),
            ("indignant", "adj", "phẫn nộ (vì bất công)", "angry because of unfair treatment", "He was indignant at the suggestion that he had cheated.", ["resentful", "aggrieved"]),
            ("earnest", "adj", "nghiêm túc, chân thành", "sincere and serious in intention", "Despite his earnest efforts, the young clerk could not please his employer.", ["sincere", "solemn"]),
            ("whimsical", "adj", "kỳ quặc, ngộ nghĩnh", "playfully unusual or fanciful", "The cottage was decorated in a whimsical style, with painted birds on every door.", ["fanciful", "quirky"]),
            ("resigned", "adj", "cam chịu", "accepting something unpleasant that cannot be changed", "With a resigned sigh, she folded the letter and returned to her work.", ["accepting", "submissive"]),
        ],
    },
    {
        "id": "sat_economics", "exam": "SAT", "icon": "📈",
        "name_vi": "Kinh tế", "name_en": "Economics",
        "words": [
            ("incentive", "n", "động lực, ưu đãi khuyến khích", "something that motivates a person or firm to act", "Tax credits give companies an incentive to invest in clean energy.", ["motivation", "inducement"]),
            ("scarcity", "n", "sự khan hiếm", "a shortage of resources relative to demand", "Scarcity forces societies to decide how to allocate limited resources.", ["shortage", "dearth"]),
            ("opportunity cost", "n", "chi phí cơ hội", "the value of the best alternative given up when making a choice", "The opportunity cost of working tonight is the time I could have spent studying.", ["trade-off"]),
            ("elastic", "adj", "co giãn (cầu)", "(of demand) changing considerably when price changes", "Demand for luxury goods tends to be elastic: when prices rise, sales fall sharply.", ["responsive", "≠ inelastic"]),
            ("subsidy", "n", "khoản trợ cấp", "money given by a government to support an industry or reduce prices", "Farm subsidies keep the price of some crops artificially low.", ["grant", "aid"]),
            ("tariff", "n", "thuế quan", "a tax on imported goods", "The new tariff made foreign steel more expensive than domestic steel.", ["duty", "levy"]),
            ("inflation", "n", "lạm phát", "a general rise in prices over time", "High inflation reduced the purchasing power of workers' savings.", ["≠ deflation"]),
            ("equilibrium", "n", "trạng thái cân bằng", "a state in which supply and demand are balanced", "At the equilibrium price, the quantity supplied equals the quantity demanded.", ["balance", "stability"]),
            ("volatile", "adj", "biến động mạnh", "likely to change rapidly and unpredictably", "Oil prices were highly volatile during the crisis.", ["unstable", "erratic"]),
            ("erode", "v", "bào mòn, làm suy giảm dần", "to gradually weaken or diminish", "Years of rising prices eroded public trust in the currency.", ["undermine", "wear away"]),
            ("stagnant", "adj", "trì trệ", "showing little or no growth or activity", "Wages remained stagnant even as productivity increased.", ["sluggish", "static"]),
            ("commodity", "n", "hàng hóa cơ bản", "a raw material or basic good that can be bought and sold", "Coffee is one of the most widely traded commodities in the world.", ["good", "product"]),
            ("monopoly", "n", "sự độc quyền", "exclusive control of a market by one seller", "Without competitors, the monopoly could charge almost any price it wanted.", ["≠ competition"]),
            ("fiscal", "adj", "(thuộc) tài khóa", "relating to government taxation and spending", "The government's fiscal policy combined tax cuts with new infrastructure spending.", ["budgetary"]),
            ("surplus", "n", "thặng dư", "an amount left over after needs are met", "The country ran a trade surplus, exporting more than it imported.", ["excess", "≠ deficit"]),
            ("deficit", "n", "thâm hụt", "the amount by which spending exceeds income", "The budget deficit grew as tax revenues fell during the recession.", ["shortfall", "≠ surplus"]),
            ("allocate", "v", "phân bổ", "to distribute resources for a particular purpose", "The city allocated more funds to public transportation.", ["assign", "apportion"]),
            ("regressive", "adj", "lũy thoái (thuế)", "(of a tax) taking a larger share of income from people with lower incomes", "Sales taxes are often called regressive because poorer households spend a larger share of their income.", ["≠ progressive"]),
        ],
    },
    {
        "id": "sat_social", "exam": "SAT", "icon": "🏛️",
        "name_vi": "Lịch sử & Khoa học xã hội", "name_en": "History & Social Science",
        "words": [
            ("precedent", "n", "tiền lệ", "an earlier event or decision used as a guide for later ones", "The court's ruling set a precedent for future cases.", ["model", "standard"]),
            ("sovereignty", "n", "chủ quyền", "supreme authority over a territory", "The treaty recognized the nation's sovereignty over the islands.", ["autonomy", "independence"]),
            ("advocate", "v/n", "ủng hộ, bênh vực; người ủng hộ", "to publicly support; a person who publicly supports a cause", "She advocated for women's right to vote throughout her career.", ["champion", "promote"]),
            ("disenfranchise", "v", "tước quyền bầu cử", "to deprive someone of the right to vote", "Poll taxes were used to disenfranchise many poor citizens.", ["exclude", "≠ enfranchise"]),
            ("egalitarian", "adj", "theo chủ nghĩa bình đẳng", "believing that all people deserve equal rights and opportunities", "The founders of the commune hoped to build an egalitarian society.", ["equal", "democratic"]),
            ("partisan", "adj", "mang tính đảng phái, thiên vị", "strongly supporting one party or side", "The debate became increasingly partisan.", ["biased", "one-sided"]),
            ("unprecedented", "adj", "chưa từng có", "never done or known before", "The pandemic caused an unprecedented disruption to schooling.", ["unparalleled", "novel"]),
            ("legitimacy", "n", "tính chính danh, hợp pháp", "the quality of being accepted as lawful or justified", "The new government struggled to establish its legitimacy.", ["validity", "authority"]),
            ("ratify", "v", "phê chuẩn", "to formally approve a treaty or agreement", "Three-fourths of the states must ratify an amendment to the US Constitution.", ["approve", "endorse"]),
            ("marginalized", "adj", "bị gạt ra lề xã hội", "treated as unimportant or powerless within a society", "The study focused on the voices of marginalized communities.", ["excluded", "disadvantaged"]),
            ("consensus", "n", "sự đồng thuận", "general agreement among a group", "There is broad scientific consensus that the climate is warming.", ["agreement", "accord"]),
            ("dissent", "n/v", "sự bất đồng chính kiến", "disagreement with an official or widely held view", "The justice wrote a sharp dissent from the majority opinion.", ["objection", "disagreement"]),
            ("demographic", "adj/n", "(thuộc) nhân khẩu học; nhóm dân số", "relating to the structure of populations", "Demographic changes have reshaped the city's neighborhoods.", ["population-related"]),
            ("archival", "adj", "(thuộc) tư liệu lưu trữ", "relating to historical records kept in an archive", "Archival research revealed letters that had been lost for a century.", ["documentary", "historical"]),
            ("reform", "n/v", "cải cách", "a change made to improve a system", "The labor reforms limited the length of the working day.", ["improvement", "overhaul"]),
        ],
    },
    {
        "id": "sat_rhetoric", "exam": "SAT", "icon": "🔗",
        "name_vi": "Từ nối & Lập luận", "name_en": "Transitions & Rhetoric",
        "words": [
            ("nevertheless", "adv", "tuy vậy, dù vậy", "in spite of what has just been said", "The evidence was limited; nevertheless, the researchers published their findings.", ["nonetheless", "even so"]),
            ("consequently", "adv", "do đó, kết quả là", "as a result", "The bridge was closed for repairs; consequently, traffic doubled on nearby roads.", ["therefore", "as a result"]),
            ("conversely", "adv", "ngược lại", "in an opposite way", "Warm air rises; conversely, cool air sinks.", ["by contrast", "on the other hand"]),
            ("moreover", "adv", "hơn nữa", "in addition to what has been said", "The plan is expensive; moreover, it may not work.", ["furthermore", "in addition"]),
            ("likewise", "adv", "tương tự", "in the same way", "Bees pollinate crops; likewise, some bats pollinate fruit trees.", ["similarly"]),
            ("notwithstanding", "prep", "bất chấp", "in spite of", "Notwithstanding the criticism, the policy remained popular.", ["despite", "regardless of"]),
            ("albeit", "conj", "mặc dù (dù là)", "although", "The plan succeeded, albeit more slowly than expected.", ["though", "even if"]),
            ("substantiate", "v", "chứng minh, chứng thực", "to provide evidence to support a claim", "The author fails to substantiate her central claim.", ["support", "corroborate"]),
            ("refute", "v", "bác bỏ", "to prove a claim to be wrong", "New data refuted the long-held assumption.", ["disprove", "rebut"]),
            ("undermine", "v", "làm suy yếu", "to weaken gradually or secretly", "The findings undermine the hypothesis that prices drive demand.", ["weaken", "erode"]),
            ("qualify", "v", "giới hạn, thêm điều kiện cho (nhận định)", "to make a statement less absolute by adding a limitation", "The author qualifies her claim by noting that the study was small.", ["limit", "modify"]),
            ("concede", "v", "thừa nhận (một điểm của đối phương)", "to admit that something is true, often reluctantly", "The critic concedes that the novel's plot is gripping but faults its characters.", ["acknowledge", "admit"]),
            ("tenuous", "adj", "mong manh, thiếu cơ sở", "very weak or slight", "The link between the two events is tenuous at best.", ["flimsy", "weak"]),
            ("plausible", "adj", "hợp lý, có vẻ đúng", "seeming reasonable or probable", "The researchers offered a plausible explanation for the anomaly.", ["credible", "reasonable"]),
            ("underscore", "v", "nhấn mạnh", "to emphasize", "The results underscore the need for further research.", ["highlight", "stress"]),
        ],
    },
    # ============================== IELTS ==============================
    {
        "id": "ielts_environment", "exam": "IELTS", "icon": "🌿",
        "name_vi": "Môi trường", "name_en": "Environment",
        "words": [
            ("carbon footprint", "n", "lượng khí thải carbon (của cá nhân/tổ chức)", "the amount of carbon dioxide released by a person's or organisation's activities", "Switching to public transport can significantly reduce a person's carbon footprint.", ["reduce / shrink one's carbon footprint"]),
            ("biodiversity", "n", "đa dạng sinh học", "the variety of plant and animal life in an area", "Deforestation poses a serious threat to biodiversity.", ["preserve / protect biodiversity", "loss of biodiversity"]),
            ("renewable energy", "n", "năng lượng tái tạo", "energy from sources that are naturally replenished, such as wind or sunlight", "Governments should invest more heavily in renewable energy.", ["invest in / switch to renewable energy"]),
            ("emissions", "n", "khí thải", "gases released into the air", "Many countries have pledged to cut greenhouse gas emissions.", ["cut / curb / reduce emissions"]),
            ("deforestation", "n", "nạn phá rừng", "the clearing of forests on a large scale", "Deforestation is driven largely by the expansion of farmland.", ["large-scale / rampant deforestation"]),
            ("sustainable", "adj", "bền vững", "able to continue without damaging the environment", "Sustainable farming practices protect soil for future generations.", ["sustainable development / sustainable lifestyle"]),
            ("degradation", "n", "sự suy thoái", "the process of becoming worse in quality", "Environmental degradation threatens the livelihoods of coastal communities.", ["environmental / land degradation"]),
            ("conservation", "n", "sự bảo tồn", "the protection of natural resources and wildlife", "Conservation programmes have helped the panda population recover.", ["wildlife conservation", "conservation efforts"]),
            ("endangered species", "n", "loài có nguy cơ tuyệt chủng", "a type of animal or plant at risk of dying out", "Poaching has pushed several endangered species to the brink of extinction.", ["on the brink of extinction"]),
            ("exacerbate", "v", "làm trầm trọng thêm", "to make a problem worse", "Rising temperatures are likely to exacerbate water shortages.", ["aggravate", "worsen"]),
            ("irreversible", "adj", "không thể đảo ngược", "impossible to change back", "Some scientists warn that the damage to coral reefs may be irreversible.", ["irreversible damage / consequences"]),
            ("landfill", "n", "bãi chôn lấp rác", "a site where waste is buried", "Recycling reduces the amount of rubbish sent to landfill.", ["landfill site"]),
            ("fossil fuels", "n", "nhiên liệu hóa thạch", "fuels such as coal, oil and gas formed from ancient organisms", "Our dependence on fossil fuels must be reduced.", ["phase out / burn fossil fuels"]),
            ("eco-friendly", "adj", "thân thiện với môi trường", "not harmful to the environment", "Consumers are increasingly choosing eco-friendly packaging.", ["environmentally friendly", "green"]),
        ],
    },
    {
        "id": "ielts_education", "exam": "IELTS", "icon": "🎓",
        "name_vi": "Giáo dục", "name_en": "Education",
        "words": [
            ("curriculum", "n", "chương trình giảng dạy", "the subjects included in a course of study", "Financial literacy should be part of the school curriculum.", ["national curriculum", "broaden the curriculum"]),
            ("tertiary education", "n", "giáo dục đại học/sau phổ thông", "education at university or college level", "Access to tertiary education has expanded rapidly in Asia.", ["higher education"]),
            ("vocational training", "n", "đào tạo nghề", "training for a specific trade or job", "Vocational training can be a practical alternative to university.", ["vocational course / skills"]),
            ("rote learning", "n", "học vẹt", "learning by repetition rather than understanding", "Critics argue that rote learning discourages creativity.", ["memorisation"]),
            ("critical thinking", "n", "tư duy phản biện", "the ability to analyse information objectively", "Group projects help students develop critical thinking skills.", ["develop / foster critical thinking"]),
            ("academic performance", "n", "kết quả học tập", "how well a student does at school", "Lack of sleep can harm academic performance.", ["improve / boost academic performance"]),
            ("compulsory", "adj", "bắt buộc", "required by law or rules", "In many countries, education is compulsory until the age of sixteen.", ["mandatory", "≠ optional"]),
            ("extracurricular activities", "n", "hoạt động ngoại khóa", "activities outside the regular curriculum", "Extracurricular activities teach teamwork and leadership.", ["take part in extracurricular activities"]),
            ("tuition fees", "n", "học phí", "money paid for teaching at a school or university", "Rising tuition fees deter many students from applying to university.", ["pay / abolish tuition fees"]),
            ("lifelong learning", "n", "học tập suốt đời", "continuing to learn throughout one's life", "Rapid technological change makes lifelong learning essential.", ["promote lifelong learning"]),
            ("distance learning", "n", "học từ xa", "studying remotely, usually online", "Distance learning offers flexibility to working adults.", ["online learning", "e-learning"]),
            ("well-rounded", "adj", "phát triển toàn diện", "having a broad range of skills and experience", "Schools should aim to produce well-rounded individuals.", ["well-rounded education"]),
            ("literacy", "n", "khả năng đọc viết", "the ability to read and write", "Adult literacy rates have risen steadily.", ["digital / financial literacy"]),
            ("hands-on", "adj", "thực hành", "involving active participation rather than theory", "Hands-on experience is as valuable as classroom knowledge.", ["practical"]),
        ],
    },
    {
        "id": "ielts_technology", "exam": "IELTS", "icon": "💻",
        "name_vi": "Công nghệ", "name_en": "Technology",
        "words": [
            ("automation", "n", "tự động hóa", "the use of machines to do work previously done by people", "Automation threatens many routine jobs in manufacturing.", ["job automation"]),
            ("cutting-edge", "adj", "tiên tiến nhất", "the most advanced", "The hospital uses cutting-edge equipment for cancer treatment.", ["state-of-the-art"]),
            ("obsolete", "adj", "lỗi thời", "no longer used because something newer exists", "Many skills become obsolete within a decade.", ["outdated", "outmoded"]),
            ("digital divide", "n", "khoảng cách số", "the gap between those who have access to technology and those who do not", "Free public Wi-Fi could help narrow the digital divide.", ["bridge / narrow the digital divide"]),
            ("breakthrough", "n", "bước đột phá", "an important discovery or development", "The vaccine was hailed as a major medical breakthrough.", ["make / achieve a breakthrough"]),
            ("data privacy", "n", "quyền riêng tư dữ liệu", "the protection of personal information", "Social media companies face growing criticism over data privacy.", ["privacy concerns", "invasion of privacy"]),
            ("surveillance", "n", "sự giám sát", "close observation, especially by authorities", "The spread of CCTV has raised concerns about mass surveillance.", ["mass / state surveillance"]),
            ("disrupt", "v", "làm gián đoạn; thay đổi căn bản (một ngành)", "to interrupt or radically change an industry", "Streaming services have disrupted the traditional film industry.", ["disruptive technology"]),
            ("reliance on", "n", "sự phụ thuộc vào", "dependence on something", "Excessive reliance on smartphones may weaken memory.", ["over-reliance on", "heavy reliance on"]),
            ("screen time", "n", "thời gian dùng thiết bị điện tử", "time spent looking at a screen", "Parents should limit children's screen time.", ["limit / reduce screen time"]),
            ("innovation", "n", "sự đổi mới, sáng tạo", "a new idea, method or product", "Government funding can encourage innovation in small businesses.", ["foster / drive innovation"]),
            ("user-friendly", "adj", "dễ sử dụng", "easy to use or understand", "The app's user-friendly design appeals to older adults.", ["intuitive"]),
            ("cybersecurity", "n", "an ninh mạng", "protection of computer systems from attack", "Banks invest heavily in cybersecurity.", ["cyber attack", "data breach"]),
            ("double-edged sword", "idiom", "con dao hai lưỡi", "something with both advantages and disadvantages", "Social media is a double-edged sword for teenagers.", ["mixed blessing"]),
        ],
    },
    {
        "id": "ielts_health", "exam": "IELTS", "icon": "🩺",
        "name_vi": "Sức khỏe", "name_en": "Health",
        "words": [
            ("sedentary lifestyle", "n", "lối sống ít vận động", "a way of life involving little physical activity", "Office workers often lead a sedentary lifestyle.", ["lead a sedentary lifestyle"]),
            ("obesity", "n", "béo phì", "the condition of being very overweight", "Childhood obesity has risen sharply in urban areas.", ["childhood obesity", "obesity rates"]),
            ("preventive healthcare", "n", "y tế dự phòng", "medical care aimed at preventing illness", "Investing in preventive healthcare reduces long-term costs.", ["preventive measures"]),
            ("chronic disease", "n", "bệnh mãn tính", "a long-lasting illness", "Diabetes is a chronic disease that requires lifelong management.", ["chronic illness / condition"]),
            ("well-being", "n", "sức khỏe và hạnh phúc", "the state of being comfortable, healthy and happy", "Green spaces improve residents' mental well-being.", ["physical / mental well-being"]),
            ("nutritious", "adj", "bổ dưỡng", "containing substances good for health", "Schools should provide nutritious meals.", ["nourishing", "wholesome"]),
            ("life expectancy", "n", "tuổi thọ trung bình", "the average number of years a person is expected to live", "Life expectancy has increased thanks to better sanitation.", ["raise / increase life expectancy"]),
            ("mental health", "n", "sức khỏe tâm thần", "a person's psychological and emotional condition", "Workplace stress can damage employees' mental health.", ["mental health issues / services"]),
            ("balanced diet", "n", "chế độ ăn cân bằng", "a diet containing the right amounts of different foods", "A balanced diet is essential for growing children.", ["maintain a balanced diet"]),
            ("detrimental", "adj", "có hại", "causing harm", "Smoking is detrimental to almost every organ in the body.", ["harmful", "damaging"]),
            ("epidemic", "n", "dịch bệnh", "a widespread outbreak of disease", "Some experts describe loneliness as a modern epidemic.", ["outbreak", "pandemic"]),
            ("longevity", "n", "sự sống lâu", "long life", "Regular exercise is closely linked to longevity.", ["long life"]),
            ("burden", "n", "gánh nặng", "a heavy responsibility or cost", "An ageing population places a heavy burden on the healthcare system.", ["place / ease a burden on"]),
            ("access to healthcare", "n", "khả năng tiếp cận y tế", "the ability to obtain medical services", "Rural residents often have limited access to healthcare.", ["universal healthcare"]),
        ],
    },
    {
        "id": "ielts_work", "exam": "IELTS", "icon": "💼",
        "name_vi": "Công việc & Kinh tế", "name_en": "Work & Economy",
        "words": [
            ("unemployment rate", "n", "tỷ lệ thất nghiệp", "the percentage of people without work who are looking for a job", "The unemployment rate fell to its lowest level in a decade.", ["youth unemployment"]),
            ("work-life balance", "n", "cân bằng công việc – cuộc sống", "a healthy division of time between work and personal life", "Flexible hours help employees achieve a better work-life balance.", ["achieve / maintain a work-life balance"]),
            ("remote work", "n", "làm việc từ xa", "working from a location other than an office", "Remote work became widespread after 2020.", ["work remotely", "work from home"]),
            ("job security", "n", "sự ổn định công việc", "confidence that one will not lose one's job", "Many young people value job security over high salaries.", ["lack of job security"]),
            ("labour shortage", "n", "tình trạng thiếu lao động", "a lack of workers available", "The construction industry faces a severe labour shortage.", ["skills shortage"]),
            ("globalisation", "n", "toàn cầu hóa", "the process by which economies and cultures become interconnected", "Globalisation has created new markets for local producers.", ["economic globalisation"]),
            ("cost of living", "n", "chi phí sinh hoạt", "the amount of money needed for basic expenses", "The cost of living in major cities has soared.", ["rising cost of living"]),
            ("entrepreneur", "n", "doanh nhân khởi nghiệp", "a person who starts a business", "Young entrepreneurs need access to affordable loans.", ["entrepreneurship", "start-up"]),
            ("workforce", "n", "lực lượng lao động", "the people engaged in or available for work", "Women now make up nearly half of the workforce.", ["skilled workforce"]),
            ("gig economy", "n", "nền kinh tế việc làm tự do (gig)", "a labour market of short-term, freelance jobs", "Delivery drivers in the gig economy often lack benefits.", ["freelance work"]),
            ("income inequality", "n", "bất bình đẳng thu nhập", "the uneven distribution of income across a population", "Progressive taxation can reduce income inequality.", ["widen / narrow the income gap"]),
            ("productivity", "n", "năng suất", "the rate at which work is produced", "Short breaks can actually boost productivity.", ["boost / improve productivity"]),
            ("consumerism", "n", "chủ nghĩa tiêu dùng", "the preoccupation with buying goods", "Advertising fuels consumerism among young people.", ["materialism"]),
            ("job satisfaction", "n", "sự hài lòng với công việc", "the feeling of fulfilment one gets from work", "Job satisfaction depends more on recognition than on pay.", ["high / low job satisfaction"]),
        ],
    },
    {
        "id": "ielts_society", "exam": "IELTS", "icon": "🏙️",
        "name_vi": "Xã hội & Đô thị", "name_en": "Society & Urban Life",
        "words": [
            ("urbanisation", "n", "đô thị hóa", "the movement of people from rural to urban areas", "Rapid urbanisation has put pressure on housing and transport.", ["rapid urbanisation"]),
            ("ageing population", "n", "dân số già hóa", "a population with a rising proportion of older people", "Japan's ageing population poses economic challenges.", ["demographic shift"]),
            ("cultural identity", "n", "bản sắc văn hóa", "the sense of belonging to a particular culture", "Globalisation may weaken local cultural identity.", ["preserve cultural identity"]),
            ("social cohesion", "n", "sự gắn kết xã hội", "the bonds that bring a society together", "Community festivals strengthen social cohesion.", ["strengthen / undermine social cohesion"]),
            ("generation gap", "n", "khoảng cách thế hệ", "differences in attitudes between young and old people", "Technology has widened the generation gap.", ["bridge the generation gap"]),
            ("multicultural", "adj", "đa văn hóa", "including people of many cultures", "London is one of the most multicultural cities in the world.", ["diverse", "multicultural society"]),
            ("heritage", "n", "di sản", "valued traditions, buildings or objects passed down", "Hoi An's old town is protected as part of the nation's heritage.", ["cultural heritage", "heritage site"]),
            ("traffic congestion", "n", "ùn tắc giao thông", "a situation where roads are overcrowded with vehicles", "Traffic congestion costs cities billions in lost time.", ["ease / alleviate congestion"]),
            ("infrastructure", "n", "cơ sở hạ tầng", "basic facilities such as roads, power and water supply", "Investment in infrastructure is vital for economic growth.", ["public infrastructure"]),
            ("migration", "n", "sự di cư", "the movement of people from one place to another", "Rural-to-urban migration has reshaped the country's economy.", ["internal migration", "migrant workers"]),
            ("stereotype", "n", "khuôn mẫu, định kiến", "an oversimplified idea about a group of people", "The media often reinforces gender stereotypes.", ["reinforce / challenge stereotypes"]),
            ("affordable housing", "n", "nhà ở giá phải chăng", "housing that people on average incomes can pay for", "The city needs more affordable housing for young families.", ["housing shortage"]),
            ("crime rate", "n", "tỷ lệ tội phạm", "the number of crimes in a given population", "Better street lighting helped lower the crime rate.", ["juvenile crime"]),
            ("conform", "v", "tuân theo, làm theo số đông", "to behave according to accepted standards", "Teenagers often feel pressure to conform.", ["peer pressure"]),
        ],
    },
    {
        "id": "ielts_academic", "exam": "IELTS", "icon": "📊",
        "name_vi": "Ngôn ngữ Writing Task 1 & 2", "name_en": "Academic Writing Language",
        "words": [
            ("fluctuate", "v", "dao động, lên xuống", "to rise and fall irregularly", "Sales fluctuated between 200 and 300 units throughout the year.", ["fluctuation", "erratic"]),
            ("plummet", "v", "giảm mạnh, lao dốc", "to fall suddenly and steeply", "Coal consumption plummeted after 2015.", ["plunge", "drop sharply"]),
            ("surge", "v/n", "tăng vọt", "to increase suddenly and powerfully", "Online shopping surged during the pandemic.", ["soar", "rocket"]),
            ("peak", "v/n", "đạt đỉnh", "to reach the highest point", "Visitor numbers peaked at 5 million in 2019.", ["reach a peak", "hit a high"]),
            ("level off", "phr v", "chững lại, đi ngang", "to stop rising or falling and stay level", "Prices rose steadily before levelling off in June.", ["plateau", "stabilise"]),
            ("account for", "phr v", "chiếm (tỷ lệ)", "to form a particular amount or proportion", "Renewable sources accounted for 30% of electricity production.", ["make up", "constitute"]),
            ("marginal", "adj", "nhỏ, không đáng kể", "small and not important", "There was a marginal increase in exports.", ["slight", "negligible"]),
            ("outweigh", "v", "lớn hơn, quan trọng hơn", "to be greater or more significant than", "I believe the benefits of tourism outweigh its drawbacks.", ["the advantages outweigh the disadvantages"]),
            ("adverse", "adj", "bất lợi, tiêu cực", "harmful or unfavourable", "Excessive screen time may have adverse effects on sleep.", ["adverse effects / impact"]),
            ("to a certain extent", "phrase", "ở một mức độ nào đó", "partly but not completely", "To a certain extent, I agree that exams measure memory rather than ability.", ["to some extent", "partially"]),
            ("it is widely believed that", "phrase", "nhiều người tin rằng", "a phrase to introduce a common opinion", "It is widely believed that university education guarantees a good job.", ["it is commonly argued that"]),
            ("by contrast", "phrase", "ngược lại, trái lại", "used to compare two different things", "Rural areas saw a decline; by contrast, urban populations grew.", ["in contrast", "whereas"]),
            ("a case in point", "phrase", "một ví dụ điển hình", "an example that illustrates what is being discussed", "Singapore is a case in point of successful urban planning.", ["a prime example"]),
            ("pose a threat to", "phrase", "gây ra mối đe dọa cho", "to create a danger to", "Plastic waste poses a serious threat to marine life.", ["pose a challenge / risk"]),
        ],
    },
]


def builtin_topic_list() -> List[Dict[str, Any]]:
    return [{k: t[k] for k in ("id", "exam", "icon", "name_vi", "name_en")} for t in TOPICS]


def load_custom_file() -> Dict[str, Any]:
    try:
        with open(CUSTOM_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return {"topics": list(data.get("topics") or []), "words": list(data.get("words") or [])}
    except (OSError, json.JSONDecodeError):
        pass
    return {"topics": [], "words": []}


def _word_obj(w: Dict[str, Any]) -> Dict[str, Any]:
    related = [str(x) for x in (w.get("synonyms") or [])] + [str(x) for x in (w.get("collocations") or [])]
    if not related:
        related = [str(x) for x in (w.get("related") or [])]
    return {
        "id": str(w["id"]),
        "word": str(w.get("word", "")),
        "pos": str(w.get("pos", "")),
        "meaning_vi": str(w.get("meaning_vi", "")),
        "definition_en": str(w.get("definition_en", "")),
        "example": str(w.get("example", "")),
        "related": related,
        "antonyms": [str(x) for x in (w.get("antonyms") or [])],
        "word_family": [str(x) for x in (w.get("word_family") or [])],
        "custom": True,
    }


def get_vocab_topics(extra: Optional[Dict[str, Any]] = None, removed_ids: Optional[set] = None) -> List[Dict[str, Any]]:
    """Trả về danh sách chủ đề với từ vựng dạng object (JSON-friendly).
    extra: {"topics": [...], "words": [...]} từ DB (từ vừa duyệt, chưa có trong file).
    removed_ids: id từ custom vừa bị xoá (ẩn ngay, trước khi Vercel deploy xong)."""
    removed_ids = removed_ids or set()
    result = []
    for topic in TOPICS:
        words = []
        for idx, (word, pos, vi, en, ex, rel) in enumerate(topic["words"]):
            words.append({"id": f"{topic['id']}_{idx}", "word": word, "pos": pos, "meaning_vi": vi,
                          "definition_en": en, "example": ex, "related": rel})
        result.append({"id": topic["id"], "exam": topic["exam"], "icon": topic["icon"],
                       "name_vi": topic["name_vi"], "name_en": topic["name_en"], "words": words})

    custom = load_custom_file()
    if extra:
        custom["topics"] += list(extra.get("topics") or [])
        custom["words"] += list(extra.get("words") or [])
    by_id = {t["id"]: t for t in result}
    for t in custom["topics"]:
        if t.get("id") and t["id"] not in by_id and t.get("exam") in ("SAT", "IELTS"):
            nt = {"id": t["id"], "exam": t["exam"], "icon": t.get("icon") or "📌", "name_vi": t.get("name_vi") or t["id"],
                  "name_en": t.get("name_en") or t["id"], "words": [], "custom": True}
            result.append(nt)
            by_id[nt["id"]] = nt
    seen = set()
    for w in custom["words"]:
        wid = str(w.get("id", ""))
        topic = by_id.get(w.get("topic"))
        if not wid or wid in seen or wid in removed_ids or not topic or not w.get("word"):
            continue
        seen.add(wid)
        topic["words"].append(_word_obj(w))
    return [t for t in result if t["words"] or not t.get("custom")]


def all_words_index() -> Dict[str, List[str]]:
    """word (chữ thường) -> danh sách topic id đang chứa từ đó (để phát hiện trùng)."""
    idx: Dict[str, List[str]] = {}
    for t in get_vocab_topics():
        for w in t["words"]:
            idx.setdefault(w["word"].strip().lower(), []).append(t["id"])
    return idx
