

from selenium import webdriver
import asyncio
import json
import os
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
import Song_listener as listener
import requests


import time

def get_default_firefox_options(Firefox_Profile = "str"):
    options = Options()
    firefox_profile = FirefoxProfile(profile_directory=Firefox_Profile)
    firefox_profile.set_preference("javascript.enabled", True)
    options.profile = firefox_profile
    return options


def open_firefox(Firefox_Profile):
    global driver
    options = get_default_firefox_options(Firefox_Profile)
    driver = webdriver.Firefox(options=options)
    driver.get('http://www.youtube.com')


def read_tab():
    url = driver.current_url
    return url

def set_settings(directory):
    file_settings = os.path.join(directory, "settings.json")
    if not os.path.exists(file_settings):
        settings = {"ffmpeg" : "path to ffmpeg bin directory with /", "Firefox profile" : "Firefox Profile Path"}
        opened_settings = open(file_settings, "w")
        opened_settings.write(json.dumps(settings))
        opened_settings.close()
        return None

    opened_settings = open(file_settings, "r")
    settings = json.load(opened_settings)
    return settings

def write_output(directory, title, autor, pic_url):
    if len(title) < 28:
        file_title_small = os.path.join(directory, "title_small.txt")
        with open(file_title_small, "w", encoding="utf-8") as f:
            f.write(title)
        file_title_big = os.path.join(directory, "title_big.txt")
        with open(file_title_big, "w", encoding="utf-8") as f:
            f.write(" ")
    else:
        file_title_big = os.path.join(directory, "title_big.txt")
        with open(file_title_big, "w", encoding="utf-8") as f:
            f.write(title + "ㅤ")
        file_title_small = os.path.join(directory, "title_small.txt")
        with open(file_title_small, "w", encoding="utf-8") as f:
            f.write(" ")
    if len(autor) < 24:
        file_autor_small = os.path.join(directory, "author_small.txt")
        with open(file_autor_small, "w", encoding="utf-8") as f:
            f.write(autor)
        file_autor_big = os.path.join(directory, "author_big.txt")
        with open(file_autor_big, "w", encoding="utf-8") as f:
            f.write(" ")
    else:
        file_autor_big = os.path.join(directory, "author_big.txt")
        with open(file_autor_big, "w", encoding="utf-8") as f:
            f.write(autor + "ㅤ")
        file_autor_small = os.path.join(directory, "author_small.txt")
        with open(file_autor_small, "w", encoding="utf-8") as f:
            f.write(" ")
    file_image = os.path.join(directory, "image.jpg")
    with open(file_image, 'wb') as handle:
        response = requests.get(pic_url, stream=True)

        if not response.ok:
            print(response)

        for block in response.iter_content(1024):
            if not block:
                break

            handle.write(block)



if __name__ == '__main__':
    current_directory = os.getcwd()
    configuration = set_settings(current_directory)
    if configuration is not None:
        open_firefox(configuration["Firefox profile"])
        Previous_url = read_tab()
        while True:
            try:
                Actual_url = read_tab()
            except:
                break
            try:
                if Actual_url != Previous_url:
                    listener.create_environ(configuration["ffmpeg"])
                    song = asyncio.run(listener.reconocer_cancion_stream(Actual_url))
                    write_output(current_directory, song["title"], song["subtitle"], song["cover"])
                    Previous_url = Actual_url
            except Exception as e:
                with open(os.path.join(current_directory, "error.log"), "w", encoding="utf-8") as f:
                    f.write(str(e))



            time.sleep(5)


