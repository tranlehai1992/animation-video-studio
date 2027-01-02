# Thiết kế explainer bằng HTML, Canvas và Three.js

Nghiên cứu ngày 02/01/2027. Nguồn: [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/README.md), phiên bản package 4.0.0. Đây là ghi chú áp dụng và tiêu chí thử nghiệm cho Animation Video Studio; chưa cài hoặc chạy engine, chưa xác nhận tốc độ render hay chất lượng của toàn bộ mẫu.

Repo nguồn liệt kê 133 template trong 8 nhóm, có HTML demo, hướng dẫn mỹ thuật và các công cụ render. Không coi con số đó là 133 engine, bằng chứng giữ chân người xem hoặc số video được kiểm thử trên máy của chúng ta. Giữ 7 mode trên 4 renderer; mỗi mode có thể có nhiều recipe hình ảnh.

## 1. Chọn recipe theo điều cần kể

| Recipe tham khảo | Kỹ thuật có ích | Áp dụng |
| --- | --- | --- |
| [Machine cutaway](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/machine-cutaway-3d/STYLE.md) | Máy nguyên vẹn → cô lập bộ phận → tách lớp → ráp → hoạt động; đường dóng nhãn theo điểm trên vật thể | Mode 03/04: khóa kéo, động cơ, máy móc và cơ chế gia dụng |
| [Hardware & chip](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/branch-hardware-3d/STYLE.md) | Chuyển quy mô từ bo mạch đến linh kiện, đường dẫn và cấu trúc bên trong; vật liệu và chiếu sáng giúp phân biệt lớp | Mode 04: CPU, RAM, SSD, thiết bị điện tử; ghi rõ mô phỏng không theo tỷ lệ thật khi cần |
| [Orbital & subsea network](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/3d-globe-network/STYLE.md) | Theo cùng một tín hiệu qua nhiều môi trường; bản đồ, đường dẫn, cắt bổ và góc máy liên tục về ý nghĩa | Mode 02/04: Internet, địa lý, mạng lưới và hạ tầng |
| [Flat vector science](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/kurzgesagt-cosmos/STYLE.md) | Một vật thể trung tâm đi qua các cảnh, dùng ánh sáng và màu để cho thấy biến đổi | Mode 01/02: thí nghiệm hoặc quy luật tự nhiên |
| [Editorial paper-cut](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/teded-editorial-cutout/STYLE.md) | Rig dùng chung, các lớp xa/gần chạy tốc độ khác nhau và hành động mang thông tin | Mode 01/02/06: truyện đời sống, khoa học, lịch sử, cảm xúc |
| [Minimal dossier](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/lemmino-noir-dossier/STYLE.md) | Đưa bằng chứng lên trước, chuyển giữa sơ đồ không gian và mốc thời gian bằng điểm nhấn nhất quán | Mode 07: hồ sơ hư cấu, manh mối, lựa chọn và hệ quả; không tái hiện chi tiết vụ án thật |

Các ví dụ kênh trong nguồn là mốc nghiên cứu ngôn ngữ hình ảnh. Dùng nhân vật, màu, nội dung, sơ đồ, âm thanh và nhận diện nguyên bản; không sao chép nhận diện, footage hay nghệ thuật có quyền của kênh khác. Cần kiểm tra nguồn từng asset, giọng và âm thanh dù mã nguồn có [giấy phép MIT](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/LICENSE). Nếu tái sử dụng phần đáng kể của mã MIT, giữ thông báo bản quyền và giấy phép. Ghi nguồn/ngày cho các dữ liệu thực tế.

## 2. Đạo diễn: giải thích bằng vật thể trước chữ

- Viết một câu mô tả điều người xem sẽ thấy xảy ra với một vật thể trong không gian. Hook trong 2–3 giây là một hành động, mâu thuẫn hoặc thay đổi nhìn thấy được. Thử giấu chữ hai giây: nếu chỉ còn khung trang trí, dựng lại hành động.
- Dùng toàn cảnh để định vị, cận cảnh để thấy cơ chế, điểm nhìn khác để giải thích, rồi trở về hình ảnh ban đầu. Một chủ thể hoặc dấu hiệu nhận diện xuyên suốt giúp các cảnh không giống các slide rời.
- Chỉ giữ một nhãn/chỉ số chính và dòng phụ ngắn khi thực sự cần. Tiết chế tiến trình/badge; camera di chuyển vì cần tiết lộ chi tiết, không zoom vô nghĩa. Các cảnh có thể đứng yên có chủ đích khi người xem cần đọc hoặc cảm nhận.
- Tạo bố cục dọc ngay từ đầu, tránh cắt giữa khung ngang. Đặt nhân vật, vật thể và chữ theo vùng an toàn của từng tỷ lệ; không lấy tọa độ quảng cáo làm cam kết cho giao diện organic. Kiểm tra với overlay thực tế nếu có preview được phép.
- Tạo lời thoại trước, đo WAV/cue và dùng mốc thật để quyết định cảnh; nhịp thay đổi tiêu điểm 3–5 giây là gợi ý, không phải bắt buộc cắt cảnh hoặc ép thời lượng. Mọi explainer cần một ví dụ tương đương nhìn thấy được. Giữ liên kết hình và lời ở seam nếu dùng loop; drama cần hệ quả và nhịp lắng, không ép loop.

Nguồn: [director-playbook](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/skills/explainer-video/references/director-playbook.md), [SKILL](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/skills/explainer-video/SKILL.md). Giữ quy trình giọng đọc đã được cấp quyền, timing theo thoại, Foley đúng hành động và âm nền không lấn lời; không tự đổi sang dịch vụ TTS/API của nhà cung cấp khác.

## 3. Cầu nối Blender → WebGL (đề xuất pilot)

Thử xuất mô hình gốc nhỏ dưới dạng glTF/GLB, nạp vào Three.js, giữ rig/clip và vật liệu tương thích. Chuẩn hóa kích thước và điểm chạm mặt đất ở một group cha thay vì thay từng bone; cập nhật pose theo thời gian tuyệt đối. Tính lại bounding box của mô hình đã pose và chiếu lên màn hình sau camera update để tránh nhãn che chủ thể. [GLB loader nguồn](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/core/runtime/glb-loader.js), [recipe demo](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/styles/glb-3d-showcase/STYLE.md).

Không mặc định mọi vật liệu/light/simulation Blender giữ nguyên khi chuyển GLB. Pilot kiểm tra mô hình, khớp, clip, scale, shadow, vị trí tiếp xúc và đọc lại thời điểm theo thứ tự ngẫu nhiên; ghi thời gian render và chất lượng thật trên cùng thông số trước khi chọn WebGL thay cho Blender. Chưa xác nhận nhanh hơn.

## 4. Cửa kiểm tra hình ảnh trước full render

Nguồn có [readcheck](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/core/render/readcheck.mjs) và [hướng dẫn](https://github.com/doorlessai/explainer-video/blob/ec2b64028ac3716a5dda559dec6551c40c164ba5/skills/explainer-video/references/dual-aspect-qa.md): thu thông tin bbox của chữ theo camera, kiểm tra cắt mép, vùng giao chữ và hình 3D đã đăng ký; dùng ảnh mẫu để sàng lọc cảnh trống/đứng hình. Mặc định mã chỉ kiểm tra 8 mốc mỗi tỷ lệ, với một số ngưỡng alpha/role bỏ qua; không phải kiểm toàn bộ pixel/mọi frame hay nhận biết 100% trường hợp che mất tay. Các ngưỡng 14 px, 32% giao trên diện tích nhỏ hơn và 25% chữ chồng vùng vật thể là tiêu chí tham khảo của engine, không phải chuẩn nền tảng.

Tiêu chí cho pilot riêng:
1. Mọi nhãn/đoạn chữ quan trọng phải có bbox chữ thực, tôn trọng padding và dấu tiếng Việt; đặt obstacle cho khuôn mặt, tay, đạo cụ và điểm giải thích nếu không chủ đích che khuất.
2. Thử một shot với chữ cố tình chèn vào vật thể, một shot đúng, một shot có overlap ngắn giữa hai keyframe và một khoảng dừng có chủ đích. Cần bắt lỗi thật mà không gắn lỗi đứng hình cho reaction hold.
3. Kiểm các mốc đầu/giữa/cuối từng shot, quanh điểm tiếp xúc/cắt/chuyển máy và vùng dễ khuất; nếu đo bbox được theo từng khung thì kiểm toàn khoảng. Kiểm pose khi seek tiến/lùi/nhảy, bảo đảm khung cùng thời điểm giống nhau.
4. Kiểm đầu/cuối clip loop bằng cả hình và thoại; đối với video có giọng, xác minh luồng âm thanh tồn tại, nghe bản mux thật, so cue với hành động. Decode toàn MP4 và xác minh frame count. Kiểm thử bản dọc trước, bản ngang khi cần giao hai tỷ lệ.

## 5. Trạng thái áp dụng

- Đã đọc code, tài liệu, một số recipe và giấy phép của upstream. Mã nguồn hiện dùng Three.js và playwright-core; render cần trình duyệt phù hợp, FFmpeg và tài nguyên máy. Không tốn API sinh ảnh/video không đồng nghĩa không tốn máy, giọng, thời gian hay mọi dịch vụ.
- Các kỹ thuật bổ sung ưu tiên: **physical-first**, kiểm chữ/obstacle tự động, import GLB và recipe theo chủ đề; không coi bộ gallery phong cách là thay thế kịch bản hoặc pipeline đã có.
- Chưa thực hiện install hay test renderer; chưa cập nhật code, source skill hoặc ZIP v1.1. Pilot tiếp theo dùng mẫu gốc, lời thoại đã được cấp quyền, ghi kết quả thực nghiệm trước khi nâng phiên bản.
