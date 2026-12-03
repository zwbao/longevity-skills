"""UDR-WM encoder, architecture specified by ZhiGroup/UDIP-FA Model/model.py.

Keeps the published layer names and all BatchNorm buffers. Decoder and optimizer
state are not needed for the latent representation. See references/contract.md.
"""
import torch
from torch import nn
from presets import LATENT_DIM


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        channels = (1, 16, 32, 64, 128, 256)
        names = ("first_cnn", "first_encoder", "second_encoder", "third_encoder", "fourth_encoder")
        for name, incoming, outgoing in zip(names, channels, channels[1:]):
            setattr(self, name, nn.Sequential(
                nn.Conv3d(incoming, outgoing, 3, padding=1),
                nn.BatchNorm3d(outgoing), nn.LeakyReLU(inplace=True),
                nn.Conv3d(outgoing, outgoing, 3, padding=1),
                nn.BatchNorm3d(outgoing), nn.LeakyReLU(inplace=True)))
        self.first_max_poold = nn.MaxPool3d(2, padding=(1, 1, 1))
        self.second_max_poold = nn.MaxPool3d(2, padding=(0, 1, 0))
        self.third_max_poold = nn.MaxPool3d(2, padding=(1, 0, 1))
        self.fourth_max_poold = nn.MaxPool3d(2, padding=(0, 0, 0))
        self.encoding_mlp = nn.Linear(256 * 12 * 14 * 12, LATENT_DIM)

    def forward(self, x):
        x = self.first_cnn(x)
        for pool, block in ((self.first_max_poold, self.first_encoder),
                            (self.second_max_poold, self.second_encoder),
                            (self.third_max_poold, self.third_encoder),
                            (self.fourth_max_poold, self.fourth_encoder)):
            x = block(pool(x))
        return self.encoding_mlp(x.flatten(start_dim=1))


def load_encoder_state(state):
    # Meta initialization avoids random fallback weights and a duplicate large allocation.
    with torch.device("meta"):
        model = Encoder()
    wanted = set(model.state_dict())
    selected = {k: v for k, v in state.items() if k in wanted}
    model.load_state_dict(selected, strict=True, assign=True)
    for name, value in model.state_dict().items():
        if not torch.isfinite(value).all():
            raise RuntimeError(f"模型参数含非有限值：{name}")
    return model.eval()


class _EarlyStoppingMetadata:
    pass


class _CheckpointMetadata:
    pass


def load_encoder(path):
    # Old Lightning metadata uses class objects as dictionary keys. Substitute
    # inert local types; no Lightning modules or unrestricted pickle loading.
    allowed = [(_EarlyStoppingMetadata, "pytorch_lightning.callbacks.early_stopping.EarlyStopping"),
               (_CheckpointMetadata, "pytorch_lightning.callbacks.model_checkpoint.ModelCheckpoint")]
    with torch.serialization.safe_globals(allowed):
        checkpoint = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    return load_encoder_state(checkpoint["state_dict"])
