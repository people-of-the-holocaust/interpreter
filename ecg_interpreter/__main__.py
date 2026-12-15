import requests
import pandas as pd
from ecg_interpreter import get_raw_names, create_ppl_table, scrape_vol, get_article_content, is_key, print_ecg
from ecg_interpreter import Encyclopedia, Volume, Article, Sentence, Paragraph
from nltk.tokenize import sent_tokenize, RegexpTokenizer
from importlib.resources import files
from pathlib import Path

def main():
    # LEVEL: ENCYCLOPEDIA

    # SET UP URLS
    base_article_url = "https://muse.jhu.edu"
    vol_urls = {
        1: {
            "url": "https://muse.jhu.edu/resource_group/13",
            "title": "Volume I: Early Camps, Youth Camps, and Concentration Camps and Subcamps under the SS-Business Administration Main Office (WVHA)"
        }
        ,
        2: {
            "url": "https://muse.jhu.edu/resource_group/59",
            "title": "Volume II: Ghettos in German-Occupied Eastern Europe"
        },
        3: {
            "url": "https://muse.jhu.edu/resource_group/91",
            "title": "Volume III: Camps and Ghettos under European Regimes Aligned with Nazi Germany"
        },
        4: {
            "url": "https://muse.jhu.edu/resource_group/111",
            "title": "Volume IV: Camps and Other Detention Facilities under the German Armed Forces"
        }
    }
    # necessary for get_raw_names function
    # name_index_url = 'https://muse.jhu.edu/ushmm/index/names'

    # create session to save cookies
    session = requests.Session()

    # SET UP people_table
    # option 1: scrape ECG people index, clean names, sort into table
    # raw_ppl_names = get_raw_names(session, name_index_url)
    # ppl_df = create_ppl_table(raw_ppl_names)
    # option 2: load in table with first column as index
    ppl_csv_path = files("ecg_interpreter").joinpath("tables/people_table.csv")
    ppl_df = pd.read_csv(ppl_csv_path, index_col=0)

    # SET UP place_table
    # necessary for scrape_vol function
    place_csv_path = files("ecg_interpreter").joinpath("tables/place_table.csv")
    plc_df = pd.read_csv(place_csv_path)
    with open("error_log.txt", "w") as f:
        f.write("Exceptions occured while processing the following articles:\n")

    print("Completed initial set up")

    ecg_node = Encyclopedia()
    paraid = 0
    for volnum, info in vol_urls.items():
        curr_vol = Volume(volnum, info["url"], info["title"])
        ecg_node.addVolume(curr_vol)

        script_dir = Path(__file__).parent

        # Build the path relative to the script
        file_path = script_dir / "data" / f"vol{volnum}"
        try:
            txt_files = [file.name for file in file_path.rglob("*.txt")]
            for txt in txt_files:
                print(txt)
                txt_path = file_path / txt
                with txt_path.open("r", encoding="utf-8") as file:
                    first = file.readline()
                    body = file.read()
                meta_data = first.split(",")
                lid = int(meta_data[0])
                title = meta_data[1]
                link = meta_data[2]
                curr_article = Article(title, body , txt.removesuffix(".txt"), link.strip(), lid)
                print(txt.removesuffix(".txt"))
                curr_vol.addArticle(curr_article)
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
        except:
            print("error")
            with open("error_log.txt", "a") as f:
                f.write(f"{txt}\n")
            continue


    ecg_node.insertIntoDatabase(ppl_df, plc_df)
    final_tree = print_ecg(ecg_node)
    with open("tree_output.txt", "w") as f:
        f.write(final_tree)

    return 0


if __name__ == "__main__":
    main()