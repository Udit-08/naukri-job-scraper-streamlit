import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="Naukri Job Scraper", page_icon="💼", layout="centered")

st.title("💼 Naukri Job Scraper")
st.write("Enter a job title below to scrape job listings from [Naukri.com](https://www.naukri.com).")

job_title = st.text_input("🔍 Enter Job Title:", placeholder="e.g. Python Developer, Data Analyst")

if st.button("Search"):
    if job_title.strip() == "":
        st.warning("⚠️ Please enter a valid job title.")
    else:
        with st.spinner("Scraping jobs from Naukri... Please wait ⏳"):

            # Set up Selenium driver
            chrome_options = Options()
            # chrome_options.add_argument('--headless=new')
            service = Service(executable_path="D:/web_Scraping/chromedriver.exe")
            driver = webdriver.Chrome(service=service)
            driver.get("https://www.naukri.com/")

            try:
                WebDriverWait(driver, 6).until(
                    EC.presence_of_element_located(
                        (By.XPATH, '//input[@placeholder="Enter skills / designations / companies"]')
                    )
                )

                # Search for job title
                search_box = driver.find_element(By.XPATH, '//input[@placeholder="Enter skills / designations / companies"]')
                search_box.send_keys(job_title + Keys.ENTER)

                time.sleep(5)
                soup = BeautifulSoup(driver.page_source, "html.parser")
                driver.quit()

                # Extract job data
                jobs = soup.find_all("div", class_="cust-job-tuple")
                job_list = []

                for job in jobs:
                    title_elem = job.find("a", class_="title")
                    company_elem = job.find("a", class_="comp-name")
                    location_elem = job.find("span", class_="locWdth")

                    title = title_elem.text.strip() if title_elem else None
                    company = company_elem.text.strip() if company_elem else None
                    location = location_elem.text.strip() if location_elem else None

                    job_list.append({"Title": title, "Company": company, "Location": location})

                if len(job_list) == 0:
                    st.warning("❌ No jobs found. Try a different keyword.")
                else:
                    df = pd.DataFrame(job_list)
                    st.success(f"✅ Found {len(df)} job listings for '{job_title}'.")
                    st.dataframe(df, use_container_width=True, hide_index=True)
            except Exception as e:
                driver.quit()
                st.error(f"⚠️ Error occurred: {e}")
