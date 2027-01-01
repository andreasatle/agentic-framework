# A Map of AI Model Kinds in 2026: What Each Takes In and Produces, and What Runs on a 24 GB Machine

## The map: models organized by what they take in and produce

A practitioner choosing a model can organize the field by what the model takes in and what it produces, because that pair is the most practical way to tell the kinds of models apart.
A foundation model is a model trained on broad data, generally using self-supervision (a training signal derived from the data itself, such as predicting a masked word), that can be adapted to many downstream tasks[1].
A token is the unit a model reads and writes, such as a piece of text, an image patch or a chunk of audio.
The Transformer architecture underpins most foundation models to date, and similar Transformer-based sequence modeling is now applied to text, images and speech[1].
The kinds previewed here are text to text (text generation), text to vectors (embeddings and rerankers), text and image to image (image generation and editing), audio to text (speech to text), text to audio (text to speech), image and text to text (vision-language models), text and image to video (video generation), image to labels, boxes or masks (classic task models), and numbers to numbers (time series forecasting)[2].
Output size drives cost and latency, since a model that emits a long token sequence or a dense video does more work per request than one that emits a label or a vector.
For each kind, this document asks whether it is open-weight or closed, how large it is, and whether it fits on a 24 GB GPU.

## Framing part one: open weights versus closed models

The main difference is who controls the model and how it is accessed[3].
An open-weight model makes its trained parameters available for download under the model's license or terms, while a closed model keeps them proprietary and is typically reached through hosted products or APIs[3].
'Frontier' describes capability, while 'closed' describes access, so the terms are related but not identical[3].
Open weights do not automatically make a model open source, which also requires source code and data information[3].
All Qwen3 models are publicly accessible under Apache 2.0[4].
The Llama 2 models were released to the general public for research and commercial use, but the source does not detail the community license terms[5].
Open weights let an organization control where and how the model runs and keep a specific release, whereas closed-model users depend on the provider's available versions and lifecycle policies[3].
Self-hosting makes the user responsible for inference, scaling, monitoring and availability[3].
Open-weight models handle routine workloads such as summarization, extraction, code generation and structured processing competitively[3].
Leading proprietary frontier models often perform strongly on difficult multi-step reasoning, although results vary by model and benchmark[3].
A secondary report, a codeconductor.ai blog, relays Stanford's 2026 AI Index figures from the Arena Leaderboard: as of March 2026 the top closed-weight model scored 1,503 and the top open-weight model 1,454, a gap of about 3.4%[3].
These are two snapshots relayed in a blog, not a league table.
The source presents a hybrid approach as one option, and the right mix depends on the workload, infrastructure, data requirements and need for customization[3].

## Framing part two: size classes and the 24 GB arithmetic

Models come in size classes, and the class predicts where a model can run.
The Qwen3 family includes six dense models, from Qwen3-0.6B to Qwen3-32B[4].
A single 24 GB card is the practical floor for serious local inference, which places the 20B to 35B class on one consumer GPU[6].
Frontier models run to hundreds of billions of parameters and are often Mixture-of-Experts (MoE) designs[6].

An MoE model routes each token to a few of many expert sub-networks, so its total parameter count $P_{\text{total}}$ and its activated parameter count $P_{\text{active}}$ differ[4].
The Qwen3 flagship has 235 billion total parameters and 22 billion activated per token[4].
Speed follows the active count, but memory follows the total, because every expert stays resident even when only a few route per token[6].

![Diagram of a token passing through a router to a few highlighted expert boxes among many, with the highlighted ones labeled active and the whole set labeled resident in memory.](https://atle.dev/static/agentswarm/model-map/moe-total-vs-active.svg)
*Figure 1. Only the highlighted experts work on a token, so speed follows $P_{\text{active}}$, but every expert stays loaded, so memory follows $P_{\text{total}}$.*

The memory for the weights follows from a general rule: with $P = P_{\text{total}}$ the total parameter count (the active count does not enter this formula) and $b$ the bytes stored per parameter, the weights take $M = P \times b$ bytes.
At 16-bit $b \approx 2$, at 8-bit $b \approx 1$, and at 4-bit $b \approx 0.5$, which is byte arithmetic rather than a source figure.
For a 32B model, $P = 32 \times 10^9$, so the idealized rule gives about 64 GB at 16-bit, 32 GB at 8-bit, and 16 GB at 4-bit.
At Q4_K_M, a common home-inference default, each parameter costs roughly 0.58 bytes[6].
Using that reported figure, a 32B model at Q4_K_M needs about 18 to 20 GB for weights, plus 1 to 2 GB for the KV cache and runtime, so it fits in 24 GB only with a short context[6].

![Bar chart of Idealized weight memory for a 32B model (GB). 16-bit: 64 GB; 8-bit: 32 GB; 4-bit: 16 GB; 24 GB GPU: 24 GB.](https://atle.dev/static/agentswarm/model-map/weight-memory-32b.svg)
*Figure 2. Idealized weight memory for a 32B model at three precisions, against the 24 GB card. KV cache and runtime overhead come on top.*

Weights are not the whole bill, because inference also needs the key-value (KV) cache, which grows with context length, plus runtime overhead[6].
Quantization stores each weight at lower precision, which shrinks $b$ and the weight memory[6].
The guide calls Q4_K_M the standard balance of quality and footprint, and says Q5_K_M and Q6_K raise quality at a memory cost[6].
Its 2026 advice is that 20B to 35B-class models fit better than squeezing a 70B quant onto the card[6].
The weight formula and byte counts are general arithmetic, while the 0.58-byte figure, the 18 to 20 GB estimate and the 1 to 2 GB overhead are the guide's reported figures.

## Text generation: general, reasoning and coding models

A text generation model predicts the next token given the tokens before it, and repeated prediction produces a whole text.
A token is a unit of text, such as a word or part of a word, that the model reads and writes.
Llama 2 describes its base models as auto-regressive transformers, meaning they predict each token from the tokens before it, pretrained on self-supervised data, meaning data whose labels come from the text itself[5].
A base model becomes a chat model in further stages.
In supervised fine-tuning, the model is trained on example prompts and answers, and the loss is applied only to answer tokens, so the model learns to produce answers rather than to reproduce prompts[5].
Reinforcement learning from human feedback then tunes the model toward answers people prefer, using a reward model, a network that scores a response so that the chat model can be tuned toward higher-scoring answers[5].
Text generation models are used for assistants, summarization, extraction, code completion and agents.
Qwen3's evaluations cover code generation, mathematical reasoning and agent tasks[4].

Reasoning models spend extra tokens on a step-by-step thinking phase before they answer.
Qwen3 combines a thinking mode, for complex multi-step reasoning, and a non-thinking mode, for rapid responses, in one model[4].
Its thinking budget caps the thinking length, and when the cap is reached the model answers from the reasoning so far[4].
The report states that performance rises as the thinking budget grows[4].
Qwen3 is released under Apache 2.0, with dense models from 0.6 to 32 billion parameters and two Mixture-of-Experts models[4].
Llama 2 was released to the general public for research and commercial use, with pretrained and chat models at 7, 13 and 70 billion parameters[5].
Closed models named in the sources include GPT-4o and Gemini 2.5-Pro, used as comparators in the Qwen3 report[4].

A July 2026 article names Qwen3.6-27B, Qwen3.6-35B-A3B, Gemma 4 26B, Mistral Small 3.2 24B, gpt-oss-20b and DeepSeek-R1-Distill-Qwen-32B as models that fit a single 24 GB card[6].
At Q4_K_M quantization the article estimates each parameter costs roughly 0.58 bytes, so a 32B model needs about 18 to 20 GB for weights alone[6].
Qwen3.6-27B needs roughly 16 GB, and Mistral Small 3.2 24B roughly 14 GB[6].
The article says Q8_0 and BF16 rarely fit a 30B model on one card[6].
Frontier open models such as GLM-5.2 and Kimi K2.7 are server-class and do not run on one 24 GB card[6].
These memory figures are the article's own estimates, and the article dates from 2026, while the Qwen3 report dates from 2025 and the Llama 2 paper from 2023[6, 4, 5].

## Embeddings and rerankers: turning text into search

An embedding model takes a piece of text and produces a fixed-length vector of numbers, so that texts with similar meaning land at nearby points[7].
Closeness between vectors is commonly measured by cosine similarity, the cosine of the angle between vectors $u$ and $v$: $\cos(u,v)=\frac{u\cdot v}{\lVert u\rVert\,\lVert v\rVert}$, where $u\cdot v$ is the dot product and $\lVert\cdot\rVert$ is vector length[7].
Document vectors can be computed once and stored, so a search compares one query vector against precomputed vectors, which is cheap but coarse.
A reranker instead reads the query and a candidate document together and outputs a relevance score, which in the Qwen3 reranker is the probability of a "yes" answer to a relevance question[7].
Because it reads the pair jointly it is slower per candidate but judges relevance more precisely, so systems retrieve a short list cheaply and then rerank that list.
The Qwen3 evaluation follows this pattern: the 0.6B embedding model retrieves the top-100 candidates and reranking models refine them[7].

![Flow diagram: query and stored document vectors go into an embedding search that returns the top-100 candidates, which then go to a reranker that outputs relevance scores.](https://atle.dev/static/agentswarm/model-map/retrieve-then-rerank.svg)
*Figure 3. Two stages: the embedding model retrieves top-100 candidates cheaply, and the reranker scores each query-document pair jointly.*

The training idea is contrastive learning, which CLIP applied to matching images with their captions[8].
Given a batch of N image-text pairs, CLIP maximizes the cosine similarity of the N true pairs and minimizes it for the $N^2-N$ wrong pairings, using a symmetric cross-entropy loss over these similarity scores[8].
Intuitively, the loss pulls matching pairs together and pushes mismatched pairs apart, so a lower loss means the true partner stands out more among the candidates.
The Qwen3 embedding loss is InfoNCE, a cross-entropy over similarity scores in which the positive pair is compared against negatives[7].

Uses include semantic search and retrieval-augmented generation, in which retrieved passages are given to a language model[7].
The Qwen3 Embedding and Reranker series come in 0.6B, 4B and 8B sizes, which the report presents as a choice between efficiency and effectiveness[7].
Its MTEB scores, such as 70.58 for Qwen3-8B-Embedding on the multilingual benchmark, are the authors' reported experimental results, not independent verification[7].
The Qwen3 Embedding models are released under the Apache 2.0 license[7].
By the weight arithmetic in the section on size classes, even the largest 8B embedding model needs about 16 GB for weights at 16-bit precision, so it fits comfortably on a 24 GB GPU, and quantization lowers this further.

## Image generation and image editing

Text-to-image models take a text prompt and produce an image, and the latent diffusion models of Rombach et al. are an example whose pretrained models the authors released[9].
Diffusion models learn a data distribution by gradually denoising a normally distributed variable, which corresponds to learning the reverse of a fixed Markov chain[9].
In the objective, $x_t$ is a noisy version of the input $x$, and the network is trained to predict a denoised variant of $x_t$[9].
The objective is written below, where $\epsilon_\theta$ is the network with parameters $\theta$[9].

$$
L_{DM} = \mathbb{E}_{x,\epsilon\sim\mathcal{N}(0,1),t}\left[\lVert \epsilon - \epsilon_\theta(x_t, t)\rVert_2^2\right]
$$

Pixel-space diffusion is costly: optimization often consumes hundreds of GPU days, and inference is expensive because of sequential evaluations[9].
Latent diffusion models train an autoencoder with encoder $E$ and decoder $D$, giving a smaller latent $z = E(x)$, and run diffusion on $z$; the decoder $D$ maps the final latent back to an image in a single pass[9].
The authors report a speed-up of at least 2.7 times between pixel- and latent-based diffusion models in their inpainting comparison, an experimental result[9].
For text conditioning, a transformer encodes the prompt and the UNet attends to it through cross-attention[9].

![Pipeline diagram: image x into encoder E, a smaller latent z, a diffusion step conditioned on an encoded text prompt via cross-attention, then decoder D producing the image.](https://atle.dev/static/agentswarm/model-map/latent-diffusion-pipeline.svg)
*Figure 4. Diffusion works on the small latent $z$; the decoder $D$ turns the final latent into an image in a single pass.*

Image editing takes an image and an instruction and produces an edited image; FLUX.1 Kontext is a flow matching model for this, trained on a concatenated sequence of context and instruction tokens[10].
Its rectified-flow loss is $\lVert v_\theta(z_t, t, y, c) - (\epsilon - x)\rVert_2^2$, where $z_t = (1-t)x + t\epsilon$, $x$ is the target image, $y$ the context image, $c$ the instruction, and $\epsilon$ noise[10].
The authors report local and global editing, character and style reference, and text editing, with better character preservation over several edit turns on their KontextBench of 1026 pairs[10].
The paper also reports identity degradation and visual artifacts after excessive multi-turn edits[10].
The 3 to 5 second speed for a 1024 by 1024 image is the authors' own comparison, not independent verification[10].

Open-weight examples in the sources are the latent diffusion models of Rombach et al. and FLUX.1 Kontext [dev], a 12B diffusion transformer[9, 10].
Closed examples named in the FLUX.1 Kontext paper include GPT-Image-1 and Gen-4, and FLUX.1 Kontext [pro] and [max] are proprietary variants[10].
The sources give no memory figure for these image models on a 24 GB card, so whether a given variant fits is unknown from them.

## Speech to text and text to speech

Speech to text, also called automatic speech recognition (ASR), takes audio in and produces a transcript out[11].
Whisper scales weak supervision to 680,000 hours of multilingual, multitask audio, where weak supervision means training on noisy, web-sourced transcripts rather than hand-checked ones[11].
The authors report that models trained at this scale transfer well to existing datasets zero-shot, removing the need for any dataset-specific fine-tuning to achieve high-quality results[11].
Earlier systems that reached high benchmark accuracy were tuned to one dataset, and the authors argue this makes them brittle elsewhere[11].
The best zero-shot model roughly matches a human in the authors' robustness comparison and makes 55.2% fewer errors on average than a LibriSpeech-supervised model with similar clean-test error[11].
Model sizes run from 39M parameters (Tiny) to 1550M (Large)[11].

Text to speech (TTS) turns text into speech, and VALL-E treats it as language modeling over discrete neural-codec tokens, which are compressed integer codes for short audio frames[12].
The older cascade runs phoneme, then mel-spectrogram, then waveform, and generalizes poorly to unseen speakers[12].
Given a phoneme sequence and a 3-second enrolled recording, VALL-E generates codec tokens that carry the speaker's voice, and a codec decoder turns them into a waveform[12].
In the authors' LibriSpeech test, VALL-E reached a word error rate (WER) of 5.9 against 7.7 for YourTTS, with higher speaker similarity[12].

Whisper is the open-weight example here, since the paper states that its models and inference code are released[11].
VALL-E is a research system, and the cited paper does not state whether its weights were released[12].
The sources give no memory figure for VALL-E, so its feasibility on 24 GB is unknown here.

## Vision-language models

Vision-language models take an image, and in some cases video, together with text as input, and produce text[13].
Typical uses include captioning, visual question answering, reading documents and charts, optical character recognition (OCR), and agents that read screens[13].
The common architecture is a visual encoder, a cross-modal connector, and a large language model (LLM)[13].
A visual token is an image chunk turned into a token that the LLM reads[13].
CLIP, the origin of aligning images with language, jointly trains an image encoder and a text encoder to predict the correct pairings of a batch of (image, text) examples[8].
Qwen2-VL's Naive Dynamic Resolution converts images of any resolution into a variable number of visual tokens, and more tokens keep more detail at higher compute cost[13].
Worked example: a 224 × 224 image with patch size 14 gives 224 / 14 = 16 patches per side, so 16 × 16 = 256 patches before compression[13].
The connector merges each 2 × 2 group of tokens into one, and the source reports that such an image is compressed to 66 tokens before entering the LLM[13].
Multimodal Rotary Position Embedding (M-RoPE) splits rotary position encoding into temporal, height and width components, so text, images and video share one positional scheme[13].
Qwen2-VL comes in 2B, 8B and 72B versions, described by the authors as open-weight, with GPT-4o, Gemini and Claude 3.5 Sonnet as the closed comparators named in the source[13].
These comparisons are the authors' own reported benchmark results, not independent verification[13].
By the weight arithmetic in the size-class section, the 2B model fits easily in 24 GB, while the 72B model's weights alone take about 36 GB at 4-bit and exceed 24 GB.

## Video generation

A video model takes text, an image, or an editing instruction and produces a video[14].
Video sequences are long, with 81 frames for 1280 × 720 video typical, and extended sequence lengths substantially reduce training throughput[14].
The sequence length grows with the number of frames $T$, as $L = (1 + T/4) \times H/16 \times W/16$[14].

Wan compresses video with a spatio-temporal variational autoencoder (VAE), which maps pixels into a latent space compressed in time as well as space[14].
The encoder maps the video into a latent $x \in \mathbb{R}^{1+T/4\times H/8\times W/8}$, which is fed into the diffusion transformer[14].
The diffusion transformer takes the latent as a sequence of tokens with shape $(B, L, D)$, where $B$ is the batch size, $D$ is the latent dimension, and $L$ is the sequence length[14].

Wan is an open-weight suite of 1.3B and 14B parameter models, both supporting 480p for text-to-video and image-to-video[14].
The authors report that the 1.3B model needs 8.19 GB of VRAM[14].
The sources give no VRAM figure for the 14B model, so its fit on a 24 GB card is unknown.

Downstream tasks include image-to-video, instruction-guided video editing, personal video generation, and visual text in Chinese and English[14].
Closed systems such as Sora, Kling, Runway Gen-3 and Veo 2 appear in the Wan report only as comparators[14].
The Wan benchmark and human preference results are the authors' own measurements, and the sources offer no independent verification of them[14].

## Classic task models and time series forecasting

Classic task models take an image and return a small output: a class label, boxes, or masks.
Their output spaces are small and their label sets fixed or promptable, so they are usually cheaper to run than generative models that emit long sequences of tokens or pixels.
Earlier classifiers predicted a fixed set of predetermined categories, so any other visual concept needed new labeled data[8].
CLIP (Contrastive Language-Image Pre-training) trains an image encoder and a text encoder so that matching image-text pairs have high cosine similarity in a shared embedding space[8].
For zero-shot classification, each class name is written as a text prompt, embedded with the text encoder, and the image is assigned to the most similar class by cosine similarity[8].

Segment Anything defines promptable segmentation: given points, a box, a mask or free-form text, the model returns a valid segmentation mask[15].
The Segment Anything Model (SAM) has a heavyweight image encoder that runs once per image and a lightweight mask decoder, so one image embedding can be reused with many prompts[15].
The SA-1B dataset has 11 million licensed, privacy-protecting images and 1.1 billion masks, and 99.1% of the masks were generated automatically[15].
Across 23 datasets, the authors report zero-shot single-point results as an experimental finding[15].

Chronos forecasts future values from past values, and its first step is mean scaling, which divides each value by the mean of the absolute context values $s$[16].
Quantization then maps each scaled value to one of $B$ fixed bins, each with a centre $c_j$[16].
The dequantization function maps predicted tokens to real values, which are then unscaled by multiplying by $s$[16].
As a worked example, take $s = 2$ and a value $x = 3$, so the scaled value is $\tilde{x} = 3/2 = 1.5$.
If the nearest bin centre is $c_j = 1.5$, the token decodes to $1.5$, and unscaling gives $1.5 \times 2 = 3$, recovering the value exactly; if the nearest centre were $1.4$, the decoded value would be $2.8$, so the bin width sets the error.
The models are trained on these tokens with cross-entropy, so the model performs regression via classification[16].
Chronos models range from 20M to 710M parameters[16].
The authors report strong in-domain and competitive zero-shot results, which are experimental findings from their benchmark[16].

Typical uses include inspection, annotation, medical and geospatial imagery, and demand forecasting, which the sources do not evaluate domain by domain.
The sources report no memory figure for these models on a 24 GB card, so fitting comfortably is an inference from their small size, not a reported result.

## Side by side: comparing the kinds

The table has one row per kind, with input, output, typical use, leading examples where the sources name them, and 24 GB fit.

| Kind | Input | Output | Typical use | Open-weight examples | Closed examples | 24 GB fit |
|---|---|---|---|---|---|---|
| Text generation | Text tokens | Text tokens | Chat, coding, agents | Qwen3.6-27B, gpt-oss-20b, Mistral Small 3.2 24B | GPT-4o, Gemini 2.5-Pro | Comfortable to tight at Q4_K_M for 20B-35B class[6] |
| Embeddings and rerankers | Text (query and documents) | Vector; relevance score | Semantic search, retrieval | Qwen3 Embedding and Reranker (0.6B, 4B, 8B) | Unknown | Comfortable up to 8B on a 24 GB card[7, 6] |
| Image generation and editing | Text; image plus instruction | Image | Text-to-image, editing | FLUX.1 Kontext; latent diffusion models | GPT-Image-1, Gen-4, FLUX.1 Kontext [pro] and [max] | Unknown[9, 10] |
| Speech to text | Audio | Text transcript | Transcription, subtitles | Whisper | Unknown | Unknown[11] |
| Text to speech | Text, short voice prompt | Audio (codec tokens) | Voice synthesis, cloning | VALL-E (research system; weights release not stated here) | Unknown | Unknown[12] |
| Vision-language | Image or video plus text | Text | Question answering, document reading | Qwen2-VL (2B, 8B, 72B) | GPT-4o, Gemini, Claude 3.5 Sonnet (comparators) | 2B and 7B-8B easily; 72B needs aggressive quantization or more hardware[13] |
| Video generation | Text, image or instruction | Video | Video creation, editing | Wan 1.3B and 14B | Sora, Kling, Runway Gen-3, Veo 2 | 1.3B: 8.19 GB VRAM claimed; 14B unknown[14] |
| Classic task models | Image | Label, boxes or masks | Classification, detection, segmentation | Segment Anything; CLIP | Unknown | Unknown[15, 8] |
| Time series forecasting | Numeric series | Probabilistic forecasts | Demand forecasting | Chronos (20M to 710M parameters) | Unknown | Unknown[16] |

Output size drives memory and latency, because a video contains many latent tokens while a label is a single small output.
For Mixture-of-Experts models memory tracks total parameters, so server-class frontier models do not fit on one 24 GB card[6].
Open-weight models are strong on routine workloads, while leading proprietary frontier models often perform strongly on difficult multi-step reasoning[3].

## Finding and comparing open models on Hugging Face

The Hugging Face Hub is a registry of models, datasets and Spaces, and the huggingface_hub Python library includes an HTTP client, HfApi, that can list them[17].
Calling list_models() returns an iterator, and its filter argument takes a ModelFilter whose attributes are combined as a logical AND[17].

<!-- not run: the sandbox has no network access to the Hub; the call is shown as the source documents it, for an older library version -->
```python
from huggingface_hub import HfApi, ModelFilter

api = HfApi()
filt = ModelFilter(
    task="image-classification",
    library="pytorch",
    trained_dataset="imagenet",
)
models = api.list_models(filter=filt, sort="downloads", direction=-1, limit=5)
```

The sort, direction and limit arguments order the results and keep only the top ones[17].

| Kind in this document | Hub task tag to try |
|---|---|
| Text generation | text-generation |
| Embeddings | feature-extraction |
| Image generation and editing | text-to-image |
| Speech to text | automatic-speech-recognition |
| Rerankers, vision-language, video, classic task models, time series | not in the source; use the Hub's task filter menu |

On a model page, check the parameter count, the license, and whether quantized variants are published.
The Qwen3 report links its models to the Qwen organization page on Hugging Face, and the Qwen3 Embedding models are released under Apache 2.0[4, 7].
The search guide documents version 0.14.1 of the library, so newer versions may change the API and filter arguments[17].

## Summary and self-check questions

Pick the kind of model by its input and output, such as text to text for generation, text to vectors for search, or image to labels for classification.
Then check whether the model is open-weight, meaning its trained parameters can be downloaded under a license, or closed, meaning it is reached through a provider's hosted product or API[3].
Estimate memory as parameters times bytes per parameter, plus overhead for the key-value (KV) cache and the runtime[6].
Then look candidates up on the Hugging Face Hub and check their parameter count, license and quantized variants.

- Why does a 30B Mixture-of-Experts model with 3B active parameters still need memory for all 30B parameters[6]?
- How would you estimate whether a 32B model at 4-bit fits in 24 GB[6]?
- Why use a reranker after an embedding model, given that it reads the query and document together[7]?
- Why is latent diffusion cheaper than pixel-space diffusion, and which cost does the autoencoder remove[9]?
- What is the difference between open-weight and open-source[3]?
- Which model kinds comfortably run on 24 GB, and which do not[6]?

## References

1. Bommasani, R., Hudson, D. A., Adeli, E., Altman, R., Arora, S., von Arx, S., Bernstein, M. S., Bohg, J., Bosselut, A., Brunskill, E., et al. (2021). *On the Opportunities and Risks of Foundation Models*. arXiv preprint 2108.07258. Cited at pages 3, 5, 16.
2. Taha, K. (2026). [*Generative AI for multimodal content: a survey with empirical and experimental evaluations*](https://link.springer.com/article/10.1007/s10462-026-11525-6). link.springer.com (scholarly).
3. Dhaliwal, P. (2026). [*Open-Weight vs Closed Frontier AI Models: Which Should You Use?*](https://codeconductor.ai/blog/open-weight-vs-closed-frontier-ai-models). codeconductor.ai (commercial).
4. Yang, A., Li, A., Yang, B., Zhang, B., Hui, B., Zheng, B., Yu, B., Gao, C., Huang, C., Lv, C., et al. (2025). *Qwen3 Technical Report*. arXiv preprint 2505.09388. Cited at pages 1, 2, 11, 14, 20.
5. Touvron, H., Martin, L., Stone, K., Albert, P., Almahairi, A., Babaei, Y., Bashlykov, N., Batra, S., Bhargava, P., Bhosale, S., et al. (2023). *Llama 2: Open Foundation and Fine-Tuned Chat Models*. arXiv preprint 2307.09288. Cited at pages 1, 3, 4, 9, 10.
6. Sutter, M., Sutter, M., Sutter, M. (2026). [*Best Local LLMs You Can Run on a Single 24GB GPU in 2026: Qwen, Gemma, Mistral, DeepSeek Compared*](https://www.marktechpost.com/2026/07/19/best-local-llms-you-can-run-on-a-single-24gb-gpu-in-2026-qwen-gemma-mistral-deepseek-compared?amp=). marktechpost.com (press).
7. Zhang, Y., Li, M., Long, D., Zhang, X., Lin, H., Yang, B., Xie, P., Yang, A., Liu, D., Lin, J., et al. (2025). *Qwen3 Embedding: Advancing Text Embedding and Reranking Through Foundation Models*. arXiv preprint 2506.05176. Cited at pages 1, 2, 3, 4, 8.
8. Radford, A., Kim, J. W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., Sastry, G., Askell, A., Mishkin, P., Clark, J., et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision*. arXiv preprint 2103.00020. Cited at pages 1, 4, 6.
9. Rombach, R., Blattmann, A., Lorenz, D., Esser, P., Ommer, B. (2021). *High-Resolution Image Synthesis with Latent Diffusion Models*. arXiv preprint 2112.10752.
10. Black Forest Labs, Batifol, S., Blattmann, A., Boesel, F., Consul, S., Diagne, C., Dockhorn, T., English, J., English, Z., Esser, P., et al. (2025). *FLUX.1 Kontext: Flow Matching for In-Context Image Generation and Editing in Latent Space*. arXiv preprint 2506.15742.
11. Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., Sutskever, I. (2022). *Robust Speech Recognition via Large-Scale Weak Supervision*. arXiv preprint 2212.04356. Cited at pages 1, 2, 5, 6.
12. Wang, C., Chen, S., Wu, Y., Zhang, Z., Zhou, L., Liu, S., Chen, Z., Liu, Y., Wang, H., Li, J., et al. (2023). *Neural Codec Language Models are Zero-Shot Text to Speech Synthesizers*. arXiv preprint 2301.02111. Cited at pages 1, 2, 5, 9.
13. Wang, P., Bai, S., Tan, S., Wang, S., Fan, Z., Bai, J., Chen, K., Liu, X., Wang, J., Ge, W., et al. (2024). *Qwen2-VL: Enhancing Vision-Language Model's Perception of the World at Any Resolution*. arXiv preprint 2409.12191. Cited at pages 1, 4, 5, 10.
14. Wan, T., Wang, A., Ai, B., Wen, B., Mao, C., Xie, C., Chen, D., Yu, F., Zhao, H., Yang, J., et al. (2025). *Wan: Open and Advanced Large-Scale Video Generative Models*. arXiv preprint 2503.20314. Cited at pages 1, 3, 4, 14.
15. Kirillov, A., Mintun, E., Ravi, N., Mao, H., Rolland, C., Gustafson, L., Xiao, T., Whitehead, S., Berg, A. C., Lo, W., et al. (2023). *Segment Anything*. arXiv preprint 2304.02643. Cited at pages 2, 5, 6, 9.
16. Ansari, A. F., Stella, L., Turkmen, C., Zhang, X., Mercado, P., Shen, H., Shchur, O., Rangapuram, S. S., Arango, S. P., Kapoor, S., et al. (2024). *Chronos: Learning the Language of Time Series*. arXiv preprint 2403.07815. Cited at pages 1, 5, 6, 7.
17. huggingface.co (n.d.). [*Search the Hub · Hugging Face*](https://huggingface.co/docs/huggingface_hub/v0.14.1/en/guides/search). huggingface.co (official).
