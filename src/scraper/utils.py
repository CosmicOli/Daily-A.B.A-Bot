from html import unescape
import os
import re

from selenium import common
from selenium import webdriver
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service

import scraper.globals as sg

def getHTMLFromLink(link: str, timeoutCondition: (lambda _: bool) = lambda _: True, timeoutTime: int = 0) -> str:
    options = Options()
    options.add_argument("--headless")
    
    # Due to ubuntu (which my server runs on) not having selenium manager support, I have to manually specify the path to the firefox driver (geckodriver) which is provided by default on Ubuntu with firefox
    try:
        driver = webdriver.Firefox(options=options)
    except common.exceptions.WebDriverException:
        firefox_service = Service(executable_path=os.getenv("BACKUP_GECKODRIVER_PATH"))
        driver = webdriver.Firefox(service = firefox_service, options=options)


    try:
        driver.get(link)

        # Waits until a post title is found; both the profile page and the post page have a post title, so this should work for both
        wait = WebDriverWait(driver, timeout=timeoutTime)
        wait.until(lambda _: timeoutCondition(driver.page_source))
        
        html = driver.page_source
        driver.quit()
    except Exception as e:
        driver.quit()
        raise Exception(f"Failed to get HTML from link '{link}': {e}")

    return html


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