import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    url = "https://tienphong.vn/khoi-to-bat-tam-giam-ca-si-chi-dan-nguoi-mau-an-tay-post1691717.tpo"
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=url)
        print("TITLE:", result.metadata.get("title", "Unknown") if result.metadata else "Unknown")
        print("MARKDOWN:")
        print(result.markdown[:500])

if __name__ == "__main__":
    asyncio.run(main())
