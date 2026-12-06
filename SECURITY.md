# Bảo mật (bản fork TaoF)

- API key Gemini/TTS và token YouTube/TikTok/X được lưu trong các file JSON
  cạnh chương trình, **không mã hoá**. Đừng chia sẻ cả thư mục tool sau khi
  đã nhập key/token, và đừng commit các file đó lên Git (đã có trong .gitignore).
- Ưu tiên đặt key Gemini qua biến môi trường `GEMINI_API_KEYS` (nhiều key cách
  nhau bằng dấu phẩy): key từ biến môi trường không bị ghi xuống đĩa.
- Chỉ dùng token kênh chính sau khi đã test bằng kênh phụ; key trả phí nên để
  cuối danh sách và tắt tuỳ chọn tự chuyển sang key đó nếu không muốn bị dùng
  khi key free hết quota.
