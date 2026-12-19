from html import unescape
import re
import requests
#from requests_html import AsyncHTMLSession

from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.support.wait import WebDriverWait

import scraper.globals as sg

def getHTMLFromLink(link: str) -> str:
    #asession = AsyncHTMLSession()
    #requestForPostHTML = await asession.get(link, headers=sg.headers)
    #await requestForPostHTML.html.arender()

    chrome_options = Options()
    #chrome_options.add_argument("--headless")

    driver = webdriver.Chrome(options=chrome_options)
    driver.get(link)

    # Waits until a post title is found; both the profile page and the post page have a post title, so this should work for both
    wait = WebDriverWait(driver, timeout=60)
    wait.until(lambda _ : re.search(sg.titleMatch, driver.page_source) is not None)
    
    postHTML = driver.page_source
    driver.quit()


    #requestForPostHTML = requests.get(link, headers=sg.headers)
    #postHTML = requestForPostHTML.content.decode("utf-8")
    open(f"{sg.postsDirectory}debug.html", "w", encoding="utf-8").write(postHTML)
    return postHTML


def getPostLinkFromProfileHTML(profileHTML: str) -> (str | None):
    postID = re.search(sg.postIDMatch, profileHTML)
    if postID:
        postLink = f"{sg.postLinkPrefix}{postID.group(1)}"
    else:
        postLink = None
    return postLink


def getImageLinkFromPostHTML(postHTML: str) -> (str | None):
    imagePartialLink = re.search(sg.imagePartialLinkMatch, postHTML)
    if (imagePartialLink is None):
        return None
    imageLink = imagePartialLink.group(1) + "jpg&name=4096x4096"
    return imageLink


def getBodyFromPostHTML(postHTML: str) -> (str | None):
    postBody = re.search(sg.postBodyMatch, postHTML)
    if (postBody is None):
        return None
    else:
        # I have changed how regex works now to account for the account reposting its own posts; I am not hence certain that html unescape is necessary anymore, but nevertheless I might as well keep it
        formattedBody = unescape(postBody.group(1)).replace("\\n", "\n")

        if (re.search(sg.extraLinkMatch, formattedBody) is None):
            return formattedBody
        else:
            return formattedBody[:-24]


# Decided to go for "FromText" and not "FromProfileHTML" as I see there being lots of practical purpose to using this function with other inputs
# That being said, it's not like there isn't practical purpose for the other functions, just that there is a "structure" to how the other functions interact that is denoted in their names
def getFirstOrdinalFromText(text: str) -> (str | None):
    try:
        ordinal = re.search(sg.ordinalMatch, text).group(1)
    except AttributeError:
        return None
    else:
        return ordinal


def getOrdinalsFromText(text: str) -> list[str]:
    return re.findall(sg.ordinalMatch, text)