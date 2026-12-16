# Emotion model

The model maps text to six dataset labels: joy, sadness, anger, fear, love, surprise. It is an emotion-text classifier, not a psychological assessment or diagnosis.

Text is Unicode-normalized and case-folded, then tokenized with a compact regex that preserves apostrophe negations and punctuation. Vocabulary is built only from `train.txt`; `<pad>` is ID 0 and `<unk>` ID 1. Sequences are truncated and padded to configurable maximum length. Empty messages become an unknown token for training and are rejected at inference.

The network is a trainable embedding, two-layer bidirectional LSTM, additive attention masked over valid positions, ReLU projection, dropout, and six logits. Training uses AdamW, train-derived balanced class weights, cross entropy, gradient clipping, ReduceLROnPlateau, and early stopping on validation macro F1. The test split is evaluated only after model selection. CPU is supported; CUDA is selected when available.

`ml-training/config/default.json` holds settings. Model artifacts are `model.pt` (state dict), `vocabulary.json`, and `metadata.json`; evaluation results are written separately to `evaluation.json`. The loader validates format, labels, vocabulary size and strict state-dict compatibility before serving. Artifacts are loaded once during FastAPI lifespan and never trained at startup.

No dataset is present in this repository. Put the supplied, unchanged split files in `ml-training/dataset/{train,val,test}.txt`. The loader detects tab, semicolon, comma, or pipe delimiters only when the final field is an exact recognized label; ambiguous formats fail with a clear error. It does not silently guess alternate label encodings. No accuracy is asserted until training is actually performed.
