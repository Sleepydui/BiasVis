import csv
import numpy as np
from tqdm import tqdm
from sklearn.manifold import TSNE
from transformers import AutoTokenizer, AutoModel


def embedding():
    with open("../data.csv", "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        tmp = list(reader)
        header = tmp[0]
        data = tmp[1:]
        titles = [t[header.index("项目名称")] for t in data]

    pretained = "bert-base-chinese"
    tokenizer = AutoTokenizer.from_pretrained(pretained)
    model = AutoModel.from_pretrained(pretained).cuda()
    embedding = []

    for title in tqdm(titles):
        tokenized_text = tokenizer(title, return_tensors="pt")
        for i in tokenized_text:
            tokenized_text[i] = tokenized_text[i].cuda()
        outputs = model(**tokenized_text)
        embedding.append(outputs[1].cpu().detach().numpy().tolist()[0])

    np.save("../embedding.npy", embedding)


def tSNE():
    embedding = np.load("../embedding.npy")
    tsne = TSNE(n_components=2)
    tsne.fit_transform(embedding)
    X = tsne.embedding_
    x_min, x_max = X.min(0), X.max(0)
    X_norm = (X - x_min) / (x_max - x_min)

    with open("../tsne.csv", "w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, dialect="excel")
        writer.writerow(["x", "y"])
        for i in range(X_norm.shape[0]):
            writer.writerow([X_norm[i, 0], X_norm[i, 1]])


if __name__ == "__main__":
    embedding()
    tSNE()
