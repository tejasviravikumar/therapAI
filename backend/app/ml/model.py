import torch
from torch import nn


class AdditiveAttention(nn.Module):
    def __init__(self, input_dim: int, attention_dim: int):
        super().__init__()
        self.projection = nn.Linear(input_dim, attention_dim)
        self.score = nn.Linear(attention_dim, 1, bias=False)

    def forward(self, outputs: torch.Tensor, mask: torch.Tensor):
        scores = self.score(torch.tanh(self.projection(outputs))).squeeze(-1)
        scores = scores.masked_fill(~mask, torch.finfo(scores.dtype).min)
        weights = torch.softmax(scores, dim=1) * mask.to(outputs.dtype)
        weights = weights / weights.sum(dim=1, keepdim=True).clamp_min(1e-9)
        return torch.bmm(weights.unsqueeze(1), outputs).squeeze(1), weights


class EmotionClassifier(nn.Module):
    def __init__(self, vocab_size: int = 20000, embedding_dim: int = 128,
                 hidden_dim: int = 128, layers: int = 2, dropout: float = 0.3,
                 num_classes: int = 6, pad_id: int = 0):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=pad_id)
        self.dropout = nn.Dropout(dropout)
        self.encoder = nn.LSTM(embedding_dim, hidden_dim, num_layers=layers,
                               batch_first=True, bidirectional=True,
                               dropout=dropout if layers > 1 else 0.0)
        self.attention = AdditiveAttention(hidden_dim * 2, hidden_dim)
        self.hidden = nn.Linear(hidden_dim * 2, hidden_dim)
        self.output = nn.Linear(hidden_dim, num_classes)

    def forward(self, tokens: torch.Tensor) -> torch.Tensor:
        mask = tokens.ne(0)
        lengths = mask.sum(dim=1).clamp_min(1).cpu()
        embedded = self.dropout(self.embedding(tokens))
        packed = nn.utils.rnn.pack_padded_sequence(embedded, lengths, batch_first=True, enforce_sorted=False)
        encoded, _ = self.encoder(packed)
        outputs, _ = nn.utils.rnn.pad_packed_sequence(encoded, batch_first=True, total_length=tokens.size(1))
        pooled, _ = self.attention(outputs, mask)
        return self.output(self.dropout(torch.relu(self.hidden(pooled))))
