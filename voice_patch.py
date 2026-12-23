#!/usr/bin/env python3
"""
Inline voice typing patch for Shehzad Urdu Keyboard.
Run from the ShehzadUrduKeyboard folder (the one containing app/).
Adds Android SpeechRecognizer based dictation inside the keyboard (no Google popup).
Safe to run twice. Fails loudly if the code it expects is not found.
"""
import os, sys

ROOT = os.getcwd()
KT_DIR = os.path.join(ROOT, "app/src/main/kotlin/com/roalyr/customkeyboardengine")
JV_DIR = os.path.join(ROOT, "app/src/main/java/pk/shehzad/urdukeyboard")
SERVICE = os.path.join(KT_DIR, "CustomKeyboardService.kt")
MANIFEST = os.path.join(ROOT, "app/src/main/AndroidManifest.xml")

def read(p):
    with open(p, encoding="utf-8") as f: return f.read()
def write(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)
def die(msg):
    print("VOICE PATCH FAILED: " + msg); sys.exit(1)

INLINE_VOICE = r'''package com.roalyr.customkeyboardengine

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer

/** Dictation that runs inside the keyboard (no Google dialog). Urdu (Pakistan). */
class InlineVoice(private val context: Context, private val listener: Listener) {

    interface Listener {
        fun onListening()
        fun onPartial(text: String)
        fun onFinal(text: String)
        fun onFailed(message: String)
    }

    private var recognizer: SpeechRecognizer? = null
    private var session = 0
    private val main = Handler(Looper.getMainLooper())

    var active = false
        private set

    fun hasPermission(): Boolean =
        context.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

    fun isAvailable(): Boolean = SpeechRecognizer.isRecognitionAvailable(context)

    fun start() {
        release()
        val mine = ++session
        val r = SpeechRecognizer.createSpeechRecognizer(context)
        recognizer = r
        r.setRecognitionListener(object : RecognitionListener {
            override fun onReadyForSpeech(params: Bundle?) {
                if (mine == session) listener.onListening()
            }
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(rmsdB: Float) {}
            override fun onBufferReceived(buffer: ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onEvent(eventType: Int, params: Bundle?) {}
            override fun onPartialResults(partialResults: Bundle?) {
                if (mine != session) return
                val t = firstResult(partialResults) ?: return
                listener.onPartial(t)
            }
            override fun onResults(results: Bundle?) {
                if (mine != session) return
                active = false
                val t = firstResult(results)
                if (t.isNullOrBlank()) listener.onFailed("کوئی آواز نہیں") else listener.onFinal(t.trim())
                release()
            }
            override fun onError(error: Int) {
                if (mine != session) return
                active = false
                listener.onFailed(messageFor(error))
                release()
            }
        })
        val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ur-PK")
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, context.packageName)
        }
        active = true
        r.startListening(i)
    }

    /** Finish: the recogniser delivers the final text. */
    fun stop() {
        try { recognizer?.stopListening() } catch (e: Exception) { }
    }

    /** Abort and ignore anything still arriving. */
    fun cancel() {
        session++
        active = false
        release()
    }

    private fun release() {
        val r = recognizer ?: return
        recognizer = null
        main.post {
            try { r.cancel() } catch (e: Exception) { }
            try { r.destroy() } catch (e: Exception) { }
        }
    }

    private fun firstResult(b: Bundle?): String? =
        b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()

    private fun messageFor(error: Int): String = when (error) {
        SpeechRecognizer.ERROR_NETWORK, SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "انٹرنیٹ نہیں"
        SpeechRecognizer.ERROR_AUDIO -> "مائیک نہیں چل رہا"
        SpeechRecognizer.ERROR_SERVER -> "سروس میں خرابی"
        SpeechRecognizer.ERROR_SPEECH_TIMEOUT, SpeechRecognizer.ERROR_NO_MATCH -> "کوئی آواز نہیں"
        SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "مصروف ہے، دوبارہ دبائیں"
        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "مائیک کی اجازت دیں"
        else -> "دوبارہ کوشش کریں"
    }
}
'''

PERMISSION_ACTIVITY = r'''package pk.shehzad.urdukeyboard;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.widget.Toast;

/** Transparent screen that only asks for the microphone permission once. */
public class VoicePermissionActivity extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
            finish();
            return;
        }
        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 41);
    }

    @Override public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        super.onRequestPermissionsResult(code, perms, results);
        boolean ok = results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED;
        Toast.makeText(this, ok ? "مائیک کی اجازت مل گئی، اب مائیک دبائیں" : "آواز سے لکھنے کے لیے مائیک کی اجازت ضروری ہے", Toast.LENGTH_LONG).show();
        finish();
    }
}
'''

NEW_VOICE_BLOCK = r'''    // Voice typing: dictation runs inside the keyboard (InlineVoice), the text appears live.
    private var inlineVoice: InlineVoice? = null
    private var voiceStatus: String? = null
    private var voicePrefix = ""

    private val voiceListener = object : InlineVoice.Listener {
        override fun onListening() { setVoiceStatus("● بولیے…") }
        override fun onPartial(text: String) {
            currentInputConnection?.setComposingText(voicePrefix + text, 1)
        }
        override fun onFinal(text: String) {
            currentInputConnection?.commitText(voicePrefix + text + " ", 1)   // replaces the live text
            setVoiceStatus(null)
        }
        override fun onFailed(message: String) {
            currentInputConnection?.setComposingText("", 1)
            currentInputConnection?.finishComposingText()
            setVoiceStatus(message)
            uiHandler.postDelayed({ if (voiceStatus == message) setVoiceStatus(null) }, 2000)
        }
    }

    private fun setVoiceStatus(s: String?) {
        voiceStatus = s
        updateSuggestions()
    }

    private fun stopVoice() { inlineVoice?.stop() }

    private fun cancelVoice() {
        val had = voiceStatus != null
        inlineVoice?.cancel()
        if (had) {
            currentInputConnection?.setComposingText("", 1)
            currentInputConnection?.finishComposingText()
        }
        voiceStatus = null
        if (had) updateSuggestions()
    }

    private fun openVoiceInput() {
        if (inlineVoice?.active == true) { stopVoice(); return }   // tap the mic again to finish
        flushRomanBuffer()
        val voice = inlineVoice ?: InlineVoice(this, voiceListener).also { inlineVoice = it }
        if (!voice.hasPermission()) {
            try {
                startActivity(Intent(this, pk.shehzad.urdukeyboard.VoicePermissionActivity::class.java)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            } catch (e: Exception) {
                Log.w(TAG, "Mic permission screen unavailable: ${e.message}")
            }
            return
        }
        if (!voice.isAvailable()) {
            // No speech service for in-keyboard dictation: use the old full-screen way.
            try {
                startActivity(Intent(this, VoiceInputActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            } catch (e: Exception) {
                Log.w(TAG, "Voice input unavailable: ${e.message}")
            }
            return
        }
        val before = currentInputConnection?.getTextBeforeCursor(1, 0)?.toString() ?: ""
        voicePrefix = if (before.isNotEmpty() && !before.last().isWhitespace()) " " else ""
        setVoiceStatus("● …")
        voice.start()
    }

'''

def patch_service():
    s = read(SERVICE)
    if "InlineVoice" in s:
        print("service already patched"); return
    # 1. replace openVoiceInput()
    a = s.find("    private fun openVoiceInput() {")
    b = s.find("    private fun consumeVoicePending() {")
    if a < 0 or b < 0 or b < a: die("openVoiceInput()/consumeVoicePending() not found")
    s = s[:a] + NEW_VOICE_BLOCK + s[b:]

    # 2. suggestion bar shows the voice status
    old = "        slots.forEachIndexed { i, key -> key.label = currentSuggestions.getOrNull(i) ?: \"\" }\n"
    new = ("        val vs = voiceStatus\n"
           "        val mid = if (slots.size > 1) 1 else 0\n"
           "        slots.forEachIndexed { i, key ->\n"
           "            key.label = if (vs != null) (if (i == mid) vs else \"\") else (currentSuggestions.getOrNull(i) ?: \"\")\n"
           "        }\n")
    if old not in s: die("applySuggestionLabels line not found")
    s = s.replace(old, new, 1)

    # 3. tapping the status text must not insert it
    old = "    private fun handleSuggestionTap(label: String?) {\n"
    new = old + ("        if (voiceStatus != null) {\n"
                 "            if (inlineVoice?.active == true) stopVoice() else setVoiceStatus(null)\n"
                 "            return\n"
                 "        }\n")
    if old not in s: die("handleSuggestionTap not found")
    s = s.replace(old, new, 1)

    # 4. typing any other key while listening cancels dictation
    old = "            override fun onKey(code: Int?, label: CharSequence?) {\n"
    new = old + ("                if (code != Constants.KEYCODE_SUGGESTION && code != Constants.KEYCODE_VOICE_INPUT && voiceStatus != null) cancelVoice()\n")
    if old not in s: die("onKey listener not found")
    s = s.replace(old, new, 1)

    # 5. keyboard hidden / service destroyed
    old = "        super.onFinishInputView(finishingInput)\n"
    if old not in s: die("onFinishInputView not found")
    s = s.replace(old, old + "        cancelVoice()\n", 1)
    old = "        clipboardManager.removePrimaryClipChangedListener(clipboardListener)\n"
    if old not in s: die("onDestroy anchor not found")
    s = s.replace(old, old + "        inlineVoice?.cancel()\n", 1)

    write(SERVICE, s)
    print("service patched")

def patch_manifest():
    m = read(MANIFEST)
    if "RECORD_AUDIO" in m:
        print("manifest already patched"); return
    a = '    <uses-permission android:name="android.permission.VIBRATE" />\n'
    if a not in m: die("VIBRATE permission anchor not found in manifest")
    m = m.replace(a, a + '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n', 1)
    b = "    <application"
    if b not in m: die("<application> not found in manifest")
    q = ('    <queries>\n'
         '        <intent><action android:name="android.speech.RecognitionService" /></intent>\n'
         '    </queries>\n\n')
    if "android.speech.RecognitionService" not in m:
        m = m.replace(b, q + b, 1)
    c = '        <activity android:name=".VoiceInputActivity" android:exported="false" />\n'
    if c not in m: die("VoiceInputActivity declaration not found in manifest")
    m = m.replace(c, c + '        <activity android:name=".VoicePermissionActivity" android:exported="false"\n'
                         '            android:theme="@android:style/Theme.Translucent.NoTitleBar" />\n', 1)
    write(MANIFEST, m)
    print("manifest patched")

def main():
    for p in (SERVICE, MANIFEST):
        if not os.path.exists(p): die("missing " + p + " (run from the ShehzadUrduKeyboard folder)")
    write(os.path.join(KT_DIR, "InlineVoice.kt"), INLINE_VOICE)
    write(os.path.join(JV_DIR, "VoicePermissionActivity.java"), PERMISSION_ACTIVITY)
    patch_service()
    patch_manifest()
    print("VOICE PATCH OK")

main()
