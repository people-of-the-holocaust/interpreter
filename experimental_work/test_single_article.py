from ecg_interpreter import Encyclopedia, Volume, Article, Sentence

import requests
import pandas as pd
from ecg_interpreter import get_raw_names, create_ppl_table, scrape_vol, get_article_content, print_ecg, is_key
from ecg_interpreter import Encyclopedia, Volume, Article, Sentence, Paragraph
from nltk.tokenize import sent_tokenize, RegexpTokenizer
from importlib.resources import files
from pathlib import Path

def main():
    ppl_csv_path = files("ecg_interpreter").joinpath("tables/people_table.csv")
    ppl_df = pd.read_csv(ppl_csv_path, index_col=0)

    place_csv_path = files("ecg_interpreter").joinpath("tables/place_table.csv")
    plc_df = pd.read_csv(place_csv_path)

    print("Completed initial set up")

    ecg_node = Encyclopedia()

    curr_vol = Volume(1, "url", "title")
    ecg_node.addVolume(curr_vol)

    # get links for content articles
    # option 1: scrape volume page, save into df
    # article_links = scrape_vol(vurl, plc_df, session, vnum)
    # # option 2: load in table with first column as index
    # file_name = "tables/vol" + str(vnum) + "_article_links.csv"
    # article_links_csv_path = files("ecg_interpreter").joinpath(file_name)
    # article_links = pd.read_csv(article_links_csv_path, index_col=0)

    script_dir = Path(__file__).parent.parent

    # Build the path relative to the script
    file_path = script_dir / "ecg_interpreter" / "data" / "vol3" / "3837.txt"

    with file_path.open("r", encoding="utf-8") as file:
        first = file.readline()
        body = file.read()
    meta_data = first.split(",")
    lid = int(meta_data[0])
    title = meta_data[1]
    link = meta_data[2]
    paraid = 0
        # CREATE article node
    curr_article = Article(title, body , 1, link, lid)
    curr_vol.addArticle(curr_article)
    #Paragraph ids are going to be unique through article foreign key and paragraph number within article.
    position = 0
    for para in RegexpTokenizer(r'[\r\n]+', gaps=True).tokenize(body):
        paraid += 1
        position += 1
        curr_para = Paragraph(para, paraid, position)
        curr_article.addParagraph(curr_para)
        # split article body into sentences
        sentences = sent_tokenize(para)
        for sent in sentences:
            # check if sent is KEY, get pids from sent
            pids = is_key(sent, ppl_df)
            if type(pids) == list and len(pids) > 0:
                # CREATE sentence node
                curr_sent = Sentence(sent, pids)
                curr_para.addSent(curr_sent)

# # get all actions for this volume, save into activity_df
# # vol_actions = curr_vol.getActions()
# # vol_acts_as_dicts = [vars(act) for act in vol_actions]
# # activity_df = pd.concat([activity_df, pd.DataFrame(vol_acts_as_dicts)], ignore_index=True)
# # activity_csv_path = files("ecg_interpreter").joinpath("tables/activity_table.csv")
# # activity_df.to_csv(activity_csv_path)
# # get all actions for this volume into the database
# # curr_vol.insertIntoDatabase()
# print("Updated activities for volume", vnum)

#     # ecg_node.insertIntoDatabase()
#     # export activity_df to csv
#     # activity_csv_path = files("ecg_interpreter").joinpath("tables/activity_table.csv")
#     # activity_df.to_csv(activity_csv_path)
    ecg_node.insertIntoDatabase(ppl_df, plc_df)
    final_tree = print_ecg(ecg_node)
    with open("tree_output.txt", "w") as f:
        f.write(final_tree)

    return 0


if __name__ == "__main__":
    main()