import hashlib
from typing import Any, Dict

SOUL_VIBES = [
    "Lửa & Gió — Cuốn hút từ ánh nhìn đầu tiên",
    "Trăng & Biển — Êm đềm nhưng sâu lắng khó rời",
    "Nắng & Mưa — Bù trừ hoàn hảo mọi khuyết điểm",
    "Sao Băng & Bầu Trời — Gặp đúng người, đúng thời điểm",
    "Cà Phê & Sữa — Đậm đà, càng quen càng nghiện",
    "Nam Châm Trái Dấu — Khắc khẩu nhẹ nhưng hút nhau cực mạnh",
]

LUCKY_HINTS = [
    "Số 09 • Hẹn hò tối thứ 7",
    "Số 22 • Tặng một món quà nhỏ bất ngờ",
    "Số 07 • Đi dạo phố đêm & trà sữa",
    "Số 14 • Chủ động nhắn tin trước 22h",
    "Số 88 • Chụp chung một tấm ảnh kỷ niệm",
    "Số 03 • Cùng xem một bộ phim lãng mạn",
]


def calculate_love(name1: str, name2: str) -> Dict[str, Any]:
    n1 = " ".join(name1.strip().lower().split())
    n2 = " ".join(name2.strip().lower().split())

    pair_key = "|".join(sorted([n1, n2]))
    digest = hashlib.sha256(pair_key.encode("utf-8")).hexdigest()

    # Tách các đoạn hex khác nhau để tạo chỉ số độc lập nhưng nhất quán
    v_main = int(digest[0:8], 16)
    v_pers = int(digest[8:16], 16)
    v_roma = int(digest[16:24], 16)
    v_dest = int(digest[24:32], 16)
    v_vibe = int(digest[32:40], 16)
    v_hint = int(digest[40:48], 16)

    personality = 30 + (v_pers % 71)  # 30% - 100%
    romance = 25 + (v_roma % 76)      # 25% - 100%
    destiny = 35 + (v_dest % 66)      # 35% - 100%

    # Điểm tổng hòa trộn giữa trung bình 3 chỉ số và biến thiên riêng
    avg_sub = (personality + romance + destiny) // 3
    score = max(18, min(100, (avg_sub * 2 + (20 + v_main % 81)) // 3))

    if score >= 90:
        title = "TRỜI SINH MỘT CẶP 💍"
        advice = (
            "Chỉ số đồng điệu chạm ngưỡng hoàn hảo! Hai bạn hiểu ý nhau đến mức "
            "chưa cần nói thành lời đã đoán được đối phương nghĩ gì."
        )
        prediction = "🔮 Tiên tri: Tín hiệu về chung một nhà cực sáng trong thời gian tới."
    elif score >= 78:
        title = "TÂM ĐẦU Ý HỢP 💖"
        advice = (
            "Sự kết hợp đầy năng lượng tích cực. Một người biết lắng nghe, người kia "
            "biết cách tạo niềm vui khiến mối quan hệ luôn tươi mới."
        )
        prediction = "🔮 Tiên tri: Chỉ cần một buổi hẹn riêng tư là tình cảm thăng hạng vù vù."
    elif score >= 62:
        title = "TRÊN TÌNH BẠN, DƯỚI TÌNH YÊU ✨"
        advice = (
            "Hai bạn có nhiều điểm chung thú vị nhưng cả hai đều hơi ngại ngùng. "
            "Đừng chờ đối phương đoán ý, hãy bật đèn xanh rõ ràng hơn."
        )
        prediction = "🔮 Tiên tri: Một cuộc trò chuyện muộn sẽ mở ra bước ngoặt mới."
    elif score >= 45:
        title = "DUYÊN NỢ THỬ THÁCH 😅"
        advice = (
            "Tính cách có phần trái ngược nên dễ tranh luận những chuyện nhỏ nhặt. "
            "Tuy nhiên càng va chạm lại càng hiểu và khó rời xa nhau."
        )
        prediction = "🔮 Tiên tri: Học cách nhường nhịn 1 bước sẽ giữ được hạnh phúc dài lâu."
    else:
        title = "BẠN THÂN KHÁC GIỚI 🚩"
        advice = (
            "Tần số hiện tại hợp làm tri kỷ tâm sự hoặc cạ cứng đi ăn uống hơn là yêu đương. "
            "Nếu muốn tiến xa, cả hai cần kiên nhẫn thấu hiểu nhiều hơn."
        )
        prediction = "🔮 Tiên tri: Tình bạn bền chặt trước khi nghĩ đến chuyện xa hơn."

    return {
        "score": score,
        "personality": personality,
        "romance": romance,
        "destiny": destiny,
        "vibe": SOUL_VIBES[v_vibe % len(SOUL_VIBES)],
        "lucky": LUCKY_HINTS[v_hint % len(LUCKY_HINTS)],
        "title": title,
        "advice": advice,
        "prediction": prediction,
    }