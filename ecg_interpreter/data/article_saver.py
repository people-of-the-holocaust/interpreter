import requests
import re
import pandas as pd
from nltk.tokenize import sent_tokenize, RegexpTokenizer
from importlib.resources import files
import requests
from bs4 import BeautifulSoup
from ecg_interpreter import clean_article, get_vol_article_links, scrape_vol, get_article_content


def main():
    # LEVEL: ENCYCLOPEDIA
    #place_csv_path = files("ecg_interpreter").joinpath("data/place_table.csv")
    plc_df = pd.read_csv('place_table.csv')
    # SET UP URLS
    base_article_url = "https://muse.jhu.edu"
    vol_urls = {
        1: "https://muse.jhu.edu/resource_group/13",
        2: "https://muse.jhu.edu/resource_group/59",
        3: "https://muse.jhu.edu/resource_group/91",
        4: "https://muse.jhu.edu/resource_group/111",
        5: "https://muse.jhu.edu/resource_group/209"
    }
 
    session = requests.Session()

    # SET UP error log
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
                    file.write(body)
            except:
                with open("error_log.txt", "a") as f:
                    f.write(f"{doc_num}\n")
                continue
        
        # get all actions for this volume, save into activity_df
        # vol_actions = curr_vol.getActions()
        # vol_acts_as_dicts = [vars(act) for act in vol_actions]
        # activity_df = pd.concat([activity_df, pd.DataFrame(vol_acts_as_dicts)], ignore_index=True)
        # activity_csv_path = files("ecg_interpreter").joinpath("tables/activity_table.csv")
        # activity_df.to_csv(activity_csv_path)
        # get all actions for this volume into the database
        # curr_vol.insertIntoDatabase()
        print("Updated activities for volume", vnum)

    # ecg_node.insertIntoDatabase()
    # export activity_df to csv
    # activity_csv_path = files("ecg_interpreter").joinpath("tables/activity_table.csv")
    # activity_df.to_csv(activity_csv_path)

    # final_tree = print_ecg(ecg_node)
    # with open("tree_output.txt", "w") as f:
    #     f.write(final_tree)

    return 0

if __name__ == "__main__":
        main()