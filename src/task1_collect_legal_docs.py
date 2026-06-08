"""
Task 1 — Thu thập văn bản pháp luật về ma tuý và các chất cấm.

Hướng dẫn:
    1. Tìm tối thiểu 3 văn bản pháp luật (PDF/DOCX) từ các nguồn chính thống.
    2. Tải về và lưu vào data/landing/legal/
    3. Đặt tên file rõ ràng, không dấu, có năm ban hành.

Gợi ý nguồn:
    - https://thuvienphapluat.vn
    - https://vanban.chinhphu.vn
    - https://luatvietnam.vn

Gợi ý văn bản:
    - Luật Phòng, chống ma tuý 2021 (73/2021/QH15)
    - Nghị định 105/2021/NĐ-CP
    - Bộ luật Hình sự 2015 (sửa đổi 2017) - Chương XX
    - Nghị định 57/2022/NĐ-CP về danh mục chất ma tuý
"""

import asyncio
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "landing" / "legal"

def setup_directory():
    """Tạo thư mục data/landing/legal/ nếu chưa có."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✓ Thư mục đã sẵn sàng: {DATA_DIR}")

async def download_pdf_with_playwright(url: str, filename: str):
    from playwright.async_api import async_playwright
    
    filepath = DATA_DIR / filename
    if filepath.exists():
        print(f"✓ File đã tồn tại: {filepath.name}")
        return

    print(f"Đang tải {filename} bằng trình duyệt ẩn...")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            # Tăng timeout lên 60s để trang load đủ nội dung
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            await page.pdf(path=str(filepath), format="A4")
            await browser.close()
        print(f"✓ Đã tải xong: {filepath}")
    except Exception as e:
        print(f"⚠ Lỗi khi tải {filename}: {e}")

async def main():
    setup_directory()
    
    # Sử dụng các link luatvietnam do user cung cấp
    DOCUMENTS = [
        {
            "url": "https://luatvietnam.vn/hinh-su/bo-luat-hinh-su-sua-doi-2017-115503-d1.html",
            "filename": "bo-luat-hinh-su-2017.pdf"
        },
        {
            "url": "https://luatvietnam.vn/an-ninh-trat-tu/luat-phong-chong-ma-tuy-2021-luat-so-73-2021-qh14-201171-d1.html",
            "filename": "luat-phong-chong-ma-tuy-2021.pdf"
        },
        {
            "url": "https://luatvietnam.vn/an-ninh-trat-tu/nghi-dinh-105-2021-nd-cp-213690-d1.html",
            "filename": "nghi-dinh-105-2021.pdf"
        }
    ]
    
    for doc in DOCUMENTS:
        await download_pdf_with_playwright(doc["url"], doc["filename"])

if __name__ == "__main__":
    asyncio.run(main())
