import requests
import re
import pandas as pd
from nltk.tokenize import sent_tokenize, RegexpTokenizer
from importlib.resources import files
import requests
from bs4 import BeautifulSoup
from ecg_interpreter import clean_article, scrape_vol, get_article_content


def main():
    plc_df = pd.read_csv('place_table.csv')
    base_article_url = "https://muse.jhu.edu"
    vol_urls = {
        1: "https://muse.jhu.edu/resource_group/13",
        2: "https://muse.jhu.edu/resource_group/59",
        3: "https://muse.jhu.edu/resource_group/91",
        4: "https://muse.jhu.edu/resource_group/111",
        # 5: "https://muse.jhu.edu/resource_group/209"
    }
 
    session = requests.Session()
    with open("error_log.txt", "w") as f:
        f.write("Exceptions occured while processing the following articles:\n")

    print("Completed initial set up")

    for vnum, vurl in vol_urls.items():
        print("got here")
        # get links for content articles
        # option 1: scrape volume page, save into df
        article_links = scrape_vol(vurl, plc_df, session, vnum)
        # # option 2: load in table with first column as index
        # file_name = "tables/vol" + str(vnum) + "_article_links.csv"
        # article_links_csv_path = files("ecg_interpreter").joinpath(file_name)
        # article_links = pd.read_csv(article_links_csv_path, index_col=0)

        for row in article_links.itertuples():
            lid = row.LID
            link = row.doc_link
            # link is formatted as '/document/####'
            doc_num = int(link.split("/")[-1])
            print(f"processing article {doc_num} in volume {vnum}")
            try:
                # scrape article content
                place, body = get_article_content((base_article_url + link), session)
                with open(f"vol{vnum}/{doc_num}.txt", "w", encoding="utf-8") as file:
                    file.write(f"{lid}," + re.sub("Project MUSE - ", "", place, flags = re.IGNORECASE) + f",{base_article_url}{link}" + "\n")
                    file.write(body)
            except:
                with open("error_log.txt", "a") as f:
                    print(f"error processing {doc_num}")
                    f.write(f"{doc_num}\n")
                continue

    return 0

if __name__ == "__main__":
        main()