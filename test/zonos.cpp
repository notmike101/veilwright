// Silent, single-writer benchmark. Local pipes only. All inputs pinned by zonos.py.
#include "zonos3.h"
#include "spk-encoder.h"
#include "zac.h"
#include "ggml-cpu.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fcntl.h>
#include <io.h>
#include <string>
#include <vector>

static bool send(int count, const float *pcm = nullptr) {
    return fwrite(&count, sizeof count, 1, stdout) == 1 &&
        (count <= 0 || fwrite(pcm, sizeof(float), count, stdout) == size_t(count)) &&
        fflush(stdout) == 0;
}

static bool line(zonos3_model &model, zac_model &decoder, const float *voice,
                 const std::string &text) {
    zonos3_prompt_options options;
    options.speaker_embedding = voice;
    zonos3_prompt prompt;
    if (!zonos3_build_prompt(model, text, options, prompt) || prompt.speaker_rows != 1) return false;
    auto codes = zonos3_prefill_codes(model, prompt);
    const int pre = prompt.prefill_frames;
    int drop = pre * zac_samples_per_frame(decoder);
    const float gain = zac_output_gain(decoder, -1);
    zac_stream stream;
    int end = 10000;
    bool cancelled = false, valid = true;
    auto publish = [&](std::vector<float> &pcm) {
        int skip = std::min(drop, int(pcm.size()));
        drop -= skip;
        if (skip == int(pcm.size())) return true;
        for (float &x : pcm) {
            x *= gain;
            if (!std::isfinite(x)) return false;
        }
        if (!send(int(pcm.size())-skip, pcm.data()+skip)) return false;
        int reply = getchar();
        cancelled = reply == 'X';
        return reply == 'Y' || cancelled;
    };
    auto frame = [&](int index, const int32_t *row, int width) {
        if (width != 10) return valid = false;
        const int rows = pre + index + 1;
        codes.insert(codes.end(), row, row+width);
        for (int c=0; c<width; ++c)
            if (row[c] == int(model.hp.eoa_id)) end = std::min(end, rows-1-c);
        // Wait for all ten staggered codebooks before committing a frame.
        const int ready = std::min(end, rows-width+1);
        if (ready <= stream.n_done) return true;
        std::vector<float> pcm;
        valid = zac_stream_decode(decoder, stream, codes.data(), rows, ready, pcm) && publish(pcm);
        return valid && !cancelled;
    };
    int eos = -1;
    std::vector<int32_t> generated;
    zonos3_sampling sample;
    sample.seed = 735;
    int n = zonos3_generate(model, prompt, 150, sample, 1.f, generated, eos, true, nullptr, frame);
    if (n <= 0 || !valid) return false;
    if (cancelled) return send(-1);
    if (eos <= pre || stream.n_done != eos) return false;
    std::vector<float> tail;
    return zac_stream_flush(decoder, stream, tail) && publish(tail) && send(cancelled ? -1 : 0);
}

int main() {
    _setmode(_fileno(stdin), _O_BINARY);
    _setmode(_fileno(stdout), _O_BINARY);
    spk_model encoder;
    zonos3_model model;
    zac_model decoder;
    if (!spk_load(encoder, "spk-encoder.gguf", false)) return 1;
    std::vector<float> voices[3];
    for (auto &voice : voices) {
        int n;
        if (fread(&n, 4, 1, stdin) != 1 || n < 44100 || n > 441000) return 2;
        std::vector<float> pcm(n);
        if (fread(pcm.data(), 4, n, stdin) != size_t(n) ||
            !spk_embed(encoder, pcm.data(), n, 44100, voice) || voice.size() != 192) return 3;
    }
    spk_free(encoder);
    if (!zonos3_model_load(model, "backbone-ptq.gguf", false) || model.hp.speaker_dim != 192 ||
        model.hp.n_codebooks != 10 || !zac_load(decoder, "zac-keep2.gguf", false) ||
        decoder.sample_rate != 44100) return 4;
    ggml_backend_cpu_set_n_threads(model.backend, 3);
    if (!send(0)) return 5;
    int role;
    while ((role = getchar()) != EOF) {
        char text[162];
        if (role > 2 || !fgets(text, sizeof text, stdin)) return 6;
        std::string request(text);
        if (request.size() < 2 || request.back() != '\n') return 7;
        request.pop_back();
        if (!line(model, decoder, voices[role].data(), request)) return 8;
    }
    zac_free(decoder);
    zonos3_model_free(model);
    return 0;
}
