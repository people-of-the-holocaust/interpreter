import requests
import re
import pandas as pd
from nltk.tokenize import sent_tokenize, RegexpTokenizer
from importlib.resources import files
import requests
from bs4 import BeautifulSoup

def clean_article(soup):
    # get article title and body text
    title = soup.title.text
    body_tags = soup.select("div#body")
    # clean text to return
    clean = ""
    # loop over body tags
    for body in body_tags:
        text = body.get_text()
        # remove footnote markers
        text = re.sub(r'\.\d+', '.', text)
        text = re.sub(r'\.”\d+', '.”', text)
        # remove unnecessary UI text and new lines
        text = re.sub(r'Click for larger view', '', text, flags=re.IGNORECASE)
        text = re.sub(r'View full resolution', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\[End Page \d+\]', '', text, flags = re.IGNORECASE)
        # Preserve New Lines for Paragraph functions, remove in final version
        # text = re.sub(r'\n+', '\n', text)
        # remove image credit lines
        text = re.sub(r'^.*USHMM.*$', '', text, flags=re.MULTILINE)
        # add cleaned body text to string that will be returned
        clean += text
    # return tuple with article title and clean text
    return (title, clean)

# helper function - get df containing lids and article urls (NOT including base url)
def get_vol_article_links(vol_soup, plc_df, vol_num):
    filtered_plc_df = plc_df[plc_df["Volume"] == vol_num]
    # articles = {}
    articles_df = pd.DataFrame(columns=["LID", "doc_link"])
    article_cards = vol_soup.find_all(class_="card_text")
    # look at each article entry on the page
    for card in article_cards:
        title = card.find(class_="title").text
        # check if place name is in plc_df
        row = filtered_plc_df[filtered_plc_df["Name"].str.lower() == title.lower()]
        row = row.reset_index(drop=True)
        # case 1: article is a place
        if len(row) == 1:
            doc_num = card.find(class_="action_btns")
            entries = card.select("ol li a")
            # document url is always the first list item
            if entries:
                # save lid and url ending into dict
                # articles[int(row["LID"][0])] = entries[0]["href"]
                # save lid and url ending into df
                articles_df.loc[len(articles_df)] = [int(row["LID"][0]), entries[0]["href"]]
        # case 2: article is not a place / other error - do nothing for now
        # else:
        #     print("NUMBER OF ROWS FOUND WITH", title, ":", len(row))
    # return articles
    return articles_df

# get urls (NOT including base url) for all of the content articles in a volume
def scrape_vol(vol_url, plc_df, session, vol_num):
    vol_response = session.get(vol_url)
    vol_response.raise_for_status()
    vol_soup = BeautifulSoup(vol_response.text, 'lxml')
    article_links = get_vol_article_links(vol_soup, plc_df, vol_num)
    # export article_links to csv
    file_name = "tables/vol" + str(vol_num) + "_article_links.csv"
    article_links_csv_path = files("ecg_interpreter").joinpath(file_name)
    article_links.to_csv(article_links_csv_path)
    return article_links

# get the content of an article given the full url
def get_article_content(url, session):
    article_response = session.get(url)
    article_response.raise_for_status()
    article_soup = BeautifulSoup(article_response.text, 'lxml')
    return clean_article(article_soup)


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