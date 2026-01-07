# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-06-30 16:32:06
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-07-02 21:35:13

import numpy as np
import json
from sklearn.manifold import TSNE

def tsne(vectors, metric='euclidean'):
    X = np.array(vectors).astype(float)
    X_embedded = TSNE(n_components=2, metric=metric).fit_transform(X)
    return X_embedded





if __name__ == '__main__':
    a = json.loads('[3, 4, 5]')
    b = json.loads('[3, 4, 7]')
    vectors = [a, b]
    pos = tsne(vectors, metric='euclidean')
    for p in pos:
      print(p[0], p[1])
