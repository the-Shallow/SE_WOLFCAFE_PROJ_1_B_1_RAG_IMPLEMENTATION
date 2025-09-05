import os
import requests
import pandas as pd
from pathlib import Path
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import io
import fitz
import json


def load_links(sheet_path, link_col):
    print(type(sheet_path))
    df = pd.read_excel(sheet_path) if sheet_path.endswith((".xls", ".xlsx")) else pd.read_csv(sheet_path)
    print(df.columns)
    links = df[link_col].dropna().unique().tolist()
    return links

def download_file(url,save_dir="data/pdfs"):
    os.makedirs(save_dir,exist_ok=True)
    local_filename = os.path.join(save_dir,url.split("/")[-1])

    resp = requests.get(url,stream=True)
    if resp.status_code == 200:
        with open(local_filename,"wb") as f:
            for chunk in resp.iter_content(chunk_size=1024):
                f.write(chunk)
        
        return local_filename
    return None

def extract_text_from_web(url):
    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Connection": "keep-alive",
    "Referer": "https://www.google.com/"
    }

    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retries))
    resp = requests.get(url,headers=headers,timeout=15,verify=False)
    print(resp.status_code)
    if resp.status_code == 200:
        soup = BeautifulSoup(resp.text,"html.parser")
        for script in soup(["script","style"]):
            script.decompose()
        return soup.get_text(separator="\n",strip=True)
    return ""

def extract_text_from_pdf(url):
    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Connection": "keep-alive",
    "Referer": "https://www.google.com/"
    }

    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retries))
    resp = requests.get(url,headers=headers,timeout=15,verify=False)

    if resp.status_code == 200:
        pdf_buf = io.BytesIO(resp.content)
        text_parts = []
        try:
            with fitz.open(stream=pdf_buf, filetype="pdf") as doc:
                for page in doc:
                    text_parts.append(page.get_text())
            text = "\n".join(text_parts)
        except Exception as e:
            print(f"Error reading PDF from : {e}")
            text = ""
        return text

def process_links(links):
    print(links)
    extracted_texts = []
    for url in links:
        print(url)
        if url.endswith(".pdf"):
            text = extract_text_from_pdf(url)
        else:
            text = extract_text_from_web(url)
        extracted_texts.append(text)
    return extracted_texts

def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks

if __name__ == "__main__":
    print("Hello")
    sheet_path = "E:\SE_WOLFCAFE\RAG_DOC_PROJ\Requirements_Supplementary_Information_Links.csv"
    # links = load_links(sheet_path, link_col="Unnamed: 2")
    links = [
        "https://www.federalregister.gov/documents/2023/02/23/2023-02484/special-supplemental-nutrition-program-for-women-infants-and-children-wic-online-ordering-and",
        "https://www.govinfo.gov/content/pkg/FR-2023-02-23/pdf/2023-02484.pdf",
        "https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2023.1326628/full",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC10755444/",
        "https://www.irs.gov/publications/p15b",
        "https://www.irs.gov/businesses/small-businesses-self-employed/national-standards-food-clothing-and-other-items",
        "https://www.fda.gov/food/guidance-regulation-food-and-dietary-supplements/guidance-documents-regulatory-information-topic-food-and-dietary-supplements",
        "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/small-entity-compliance-guide-laboratory-accreditation-analyses-foods-what-you-need-know",
        "https://tax.thomsonreuters.com/news/meal-delivery-platforms-multistate-sales-tax-practice-tips-and-advisory-considerations/#:~:text=21,county%20rather%20than%20the%20state.",
        "https://doh.wa.gov/sites/default/files/2025-08/FoodCodeRuleRevision-SignificantAnalysis.pdf",
        "https://bmcmedicine.biomedcentral.com/articles/10.1186/s12916-024-03747-8",
        "https://www.researchgate.net/publication/375549309_Recommended_nutrition-related_practices_for_online_food_delivery_companies",
        "https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html",
        "https://templates.upmetrics.co/wp-content/uploads/2022/07/food-delivery-business-plan-example.pdf",
        "https://jungleworks.com/download/Guide-UberEats.pdf",
        "https://www.fdrsinc.org/wp-content/uploads/2024/08/JFDR55.2_4_Peng.pdf",
        "https://www.researchgate.net/publication/360916415_Online_Food_Delivery_An_Overview_and_Bibliometric_Analysis",
        "https://riseuplabs.com/food-delivery-app-development-guidelines/",
        "https://medium.com/@ankitviddya/design-a-food-delivery-service-09f8144daf2c",
        "https://www.restaurantgrowth.com/blog/how-to-start-a-food-delivery-service/",
        "https://www.scribd.com/document/613312003/SRS-FOR-ONLINE-FOOD-DELIVERY-pdf",
        "https://www.jacksonhewitt.com/tax-help/tax-tips-topics/employment/tax-tips-for-food-delivery-drivers/",
        # "https://www.cpajournal.com/2022/07/26/the-taxability-of-third-party-food-delivery-services/",
        "https://tax.thomsonreuters.com/news/meal-delivery-platforms-multistate-sales-tax-practice-tips-and-advisory-considerations/"
    ]
    texts = process_links(links[1:])
    os.makedirs("./data",exist_ok=True)
    
    data = []
    for idx, text in enumerate(texts):
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            data.append({
                "chunk_id":f"{idx}_{i}",
                "text":chunk,
                "metadata":{
                    "source":links[idx],
                    "chunk_number":i,
                    "total_chunks":len(chunks)
                }
            })
    with open("./data/raw_text.json","w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=4)
    print(f"Found {len(links)} unique links.")