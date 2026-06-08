import requests

redirect_urls = [
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEnofEVPP5PqqAAPOMuhiwaapnbH8XEzw1xCd-US4jz_IFgHgGBBD3d0k2UGJFhQMdRKWJ7ajNWaD4bPtX-VtuInh4gxx2nZELqk0strZsyP_JdDOW1uLLEii7jlwFoGCFBD03X8Qp-jYlAuJgoo4oTWV8LTh4aU0c7_0JcTVNUKmI8trMsiq1ahhSvOr22VspOL-h6G9CVacFCuX6KrKznJXTMg3uOYAAH",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHQ3IzKZc9aN7hTogXaHxvA_cAsDBNe0dIFQZ4DNsBPqPr26dFh9ybZzX9JpYL6-SXif8ohnwywyNgU-3pVXyCY1vifhd1_CGFf1r9k794jv0Ssmk3r_KsBcV_4XADiPymxNioy69yKD_BW9TZMsavblarRZ25m-CRwCqXWvYR-BZdQBuCsDIc1pm1zfFvHzTsbdw==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF1mS3bYWwV8E-ypl10IRE5KPilzZKTse95pZ9cci4ZejsZHRV-Mxy3rb-lkzdafTFKWTwi_1XNqUabg5XDodwoBxRu6lg_Lm928fJqk5AtoMzklsxkrs8ePo76BmLtYIJpJmO_Sri6LN7WnRi4RI2yefZDyvRarbKW5EAOmEZ9ed3DvrG6p5njAs__xHXlD4ze3OE2zsMImxjUzUSL55P24J8DmMNmNa96ArSVFKY=",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH3ISlNYm0oydUPlue--mkFAmJJAQOPih6wMqLylv6dSGm8evXjhzJfSvoHlY3g6v36s1OR1qOvnvELUbuIcQanLRqBbkFkI4BXrPa0SXJDwX4en6YGKUiP3fvwVqlpDwOtSHrbIt0NiJHZDoppuf8jgzs1qMjqdPb8WzkcR7_lpdR8wXRFhqFSRddaXF8CLk1cm58ipPspjHCY9jA=",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE5pZtJoHEBDq8bA33QyGhogEsRf35HraMlIivxMPztrLWbqNKjznrsKbQlsYks_R3Tyi-l-A_TwDF1Jspwly7DklTI_9tdgccPu9UdstsIenNAf0aAFtIwtuu-VrTr-QcZThaZkdI2E-kh7CRl8kXq0RX_DBAgDuyIAzZobEVCe7_gfpORNQ8u_TOkm_HmZM1fr3M5s4MMR2nhOAm-p-HGwmn4jKfIMF7HxGMjT0GUhYS0Mq1kvux3gx0kQNP62IA8J0MAnWBggSeU89qlr7KTyHy_JCUKLGIXbeKcBHYxOadQTMj4hH1Q"
]

for url in redirect_urls:
    try:
        r = requests.get(url, allow_redirects=False)
        if r.status_code in (301, 302, 307, 308):
            print("FOUND:", r.headers.get("Location"))
        else:
            print("NO REDIRECT:", r.status_code)
    except Exception as e:
        print("ERROR:", str(e))
