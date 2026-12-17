import truststore

truststore.inject_into_ssl()  # utilise les certificats Windows (corrige CERTIFICATE_VERIFY_FAILED)

import json
import html
import urllib.request
import urllib.parse
import xmltodict
import pandas as pd
from datetime import datetime
from Document import Document
from Auteur import Auteur
from Corpus import Corpus, supprimer_balises, nettoyer_texte
from HackerNewsDocument import HackerNewsDocument
from ArxivDocument import ArxivDocument
from DocumentFactory import DocumentFactory
from SearchEngine import SearchEngine
import truststore
truststore.inject_into_ssl()
theme = "climat"
id2doc = {}
id2aut = {}
doc_id = 0
corpus = Corpus(theme)

params = {"query": theme, "tags": "story", "hitsPerPage": 50}
url = f"https://hn.algolia.com/api/v1/search?{urllib.parse.urlencode(params)}"


with urllib.request.urlopen(url) as response:
    d_hn = json.load(response)
print(d_hn.keys())

print(d_hn["nbHits"])

hits = d_hn["hits"]
print(len(hits))

print(hits[0].keys())

for hit in hits:
    titre = hit.get("title", "")
    auteur = hit.get("author", "Inconnu")
    date_pub = datetime.fromtimestamp(hit["created_at_i"])
    url_doc = (
        hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}"
    )
    texte = hit.get("story_text")
    if not texte:
        texte = hit.get("title", "")
    texte = html.unescape(texte).replace("<p>", " ").strip()
    doc = DocumentFactory.create_document(
        "Hacker News",
        titre,
        auteur,
        date_pub,
        url_doc,
        texte,
        nb_commentaires=hit.get("num_comments", 0),
    )
    corpus.add(doc)


url_arxiv = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
    {"search_query": "all :" + theme, "start": 0, "max_results": 50}
)
print(url_arxiv)

with urllib.request.urlopen(url_arxiv) as response:
    d_arxiv = xmltodict.parse(response.read())

entrees = d_arxiv["feed"].get("entry", [])

if isinstance(entrees, dict):
    entrees = [entrees]

for entree in entrees:
    titre = entree["title"].replace("\n", " ").strip()
    if isinstance(entree["author"], list):
        liste_auteurs = [a["name"] for a in entree["author"]]
    else:
        liste_auteurs = [entree["author"]["name"]]

    date_pub = datetime.strptime(entree["published"][:10], "%Y-%m-%d")
    url_doc = entree["id"]
    texte = entree["summary"].replace("\n", " ").strip()
    doc = DocumentFactory.create_document(
        "Arxiv",
        titre,
        ", ".join(liste_auteurs),
        date_pub,
        url_doc,
        texte,
        coAuteurs=liste_auteurs,
    )
    corpus.add(doc)


df = pd.DataFrame(
    [
        {"id": doc_id, "texte": doc.texte, "origine": doc.getType()}
        for doc_id, doc in corpus.id2doc.items()
    ]
)
print(df.shape)
print(df.head())
print(df["origine"].value_counts())

df.to_csv("corpus.csv", sep="\t", index=False)
df = pd.read_csv("corpus.csv", sep="\t")
print(df.shape)
print("Nombre de documents :", len(df))

for texte in df["texte"]:
    mots = texte.split(" ")
    phrases = texte.split(".")
    print(len(mots), "mots,", len(phrases), "phrases")

print("Avant filtrage :", len(df))
df = df[df["texte"].str.len() >= 20]
print("Après filtrage :", len(df))

chaine = " ".join(df["texte"])
print(len(chaine))
print(chaine[:500])

nom_recherche = input("Entrez le nom de l'auteur recherché : ").strip()

if nom_recherche in corpus.auteur:
    auteur_obj = corpus.auteur[nom_recherche]
    nb_docs = auteur_obj.ndoc

    total_caracteres = 0
    total_mots = 0

    for doc in auteur_obj.production.values():
        total_caracteres += len(doc.texte)
        total_mots += len(doc.texte.split())

    taille_moy_car = total_caracteres / nb_docs
    taille_moy_mots = total_mots / nb_docs

    print(f"\n--- Statistiques pour {auteur_obj.name} ---")
    print(f"Nombre de documents produits : {nb_docs}")
    print(f"Taille moyenne (caractères)  : {taille_moy_car:.1f} caractères")
    print(f"Taille moyenne (mots)        : {taille_moy_mots:.1f} mots")
else:
    print(f"L'auteur '{nom_recherche}' n'a pas été trouvé dans la base.")


print(corpus)
corpus.show_by_date(5)
print()
corpus.show_by_title(5)

corpus.save("corpus_climat.csv")

corpus_charge = Corpus("Climat (rechargé)")
corpus_charge.load("corpus_climat.csv")
print(corpus_charge)
corpus_charge.show_by_date(3)


corpus = Corpus("Corpus_3.1")
h1 = HackerNewsDocument(
    "T1", "A1", datetime(2026, 11, 1), "http://hn/1", "texte hn 1", 10
)
h2 = HackerNewsDocument(
    "T2", "A2", datetime(2026, 11, 2), "http://hn/2", "texte hn 2", 25
)
a1 = ArxivDocument(
    "T3", "A3", datetime(2026, 11, 3), "http://arxiv/1", "texte arxiv 1", ["A4", "A5"]
)
a2 = ArxivDocument(
    "T4", "A1", datetime(2026, 11, 4), "http://arxiv/2", "texte arxiv 2", ["A6"]
)
corpus.add(h1)
corpus.add(h2)
corpus.add(a1)
corpus.add(a2)

print(corpus)

for document in corpus.id2doc.values():
    print(document)

c1 = Corpus("climat")
c2 = Corpus("autre_nom")

print("Même instance ?", c1 is c2)
print("Nom conservé :", c2.nom)

print(f'test : {c1.concorde("climat")}')


# 2.1 supprimer_balises
print(supprimer_balises('Test <a Test="Test" rel="nofollow">ce lien</a> et <i>ça</i>'))


print(nettoyer_texte("Test <i>Test</i>!\nTest "))

#test td7
corpus = Corpus("climat")
corpus.load("corpus_climat.csv")

moteur = SearchEngine(corpus)
print(moteur.search("changement climatique", n_docs=5))



corpus.stats(5)

import pickle

corpus.save_pickle("corpus_climat.pkl")


