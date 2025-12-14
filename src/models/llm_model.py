"""
Large Language Model wrapper for federated learning.
"""
import torch.nn as nn
from transformers import AutoModel, AutoConfig

from .base_model import BaseModel


class LLMModel(BaseModel):
    """Wrapper for pre-trained language models."""
    
    def __init__(self, model_name: str = "bert-base-uncased", num_classes: int = 2,
                 freeze_base: bool = False):
        """
        Initialize LLM model.
        
        Args:
            model_name: Pre-trained model name
            num_classes: Number of output classes
            freeze_base: Whether to freeze base model weights
        """
        super(LLMModel, self).__init__()
        
        self.base_model = AutoModel.from_pretrained(model_name)
        self.config = AutoConfig.from_pretrained(model_name)
        
        if freeze_base:
            for param in self.base_model.parameters():
                param.requires_grad = False
        
        # Classification head
        hidden_size = self.config.hidden_size
        self.classifier = nn.Linear(hidden_size, num_classes)
        self.dropout = nn.Dropout(0.1)
    
    def forward(self, input_ids, attention_mask=None):
        """
        Forward pass.
        
        Args:
            input_ids: Token IDs
            attention_mask: Attention mask
        """
        outputs = self.base_model(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.pooler_output if hasattr(outputs, 'pooler_output') else outputs.last_hidden_state[:, 0]
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits

