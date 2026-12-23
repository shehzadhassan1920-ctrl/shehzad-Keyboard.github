package pk.shehzad.urdukeyboard;

import android.app.Activity;
import android.content.*;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;

/** Premium Shehzad dashboard. Android owns the real IME picker and system settings screens. */
public class MainActivity extends Activity {
    private static final int NAVY=0xFF26394B, GOLD=0xFFFFAA18, BG=0xFFF1F5FF;
    private LinearLayout page;
    private EditText preview;

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(Color.WHITE);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        showPremiumSplash();
    }

    private void showPremiumSplash(){
        LinearLayout splash=new LinearLayout(this); splash.setOrientation(LinearLayout.VERTICAL);
        splash.setGravity(Gravity.CENTER); splash.setPadding(dp(28),dp(30),dp(28),dp(30));
        splash.setBackground(gradient(0xFF0B233F,0xFF26394B,dp(28)));
        TextView mark=new TextView(this); mark.setText("ش"); mark.setTextSize(76); mark.setGravity(Gravity.CENTER);
        mark.setTextColor(GOLD); mark.setTypeface(Typeface.DEFAULT_BOLD);
        mark.setBackground(circle(0x22FFFFFF));
        LinearLayout.LayoutParams mp=new LinearLayout.LayoutParams(dp(140),dp(140)); mp.bottomMargin=dp(28); splash.addView(mark,mp);
        TextView name=new TextView(this); name.setText("SHEHZAD"); name.setTextColor(Color.WHITE); name.setTextSize(30); name.setLetterSpacing(.14f); name.setTypeface(Typeface.DEFAULT_BOLD); name.setGravity(Gravity.CENTER); splash.addView(name);
        TextView sub=new TextView(this); sub.setText("URDU KEYBOARD"); sub.setTextColor(GOLD); sub.setTextSize(18); sub.setLetterSpacing(.20f); sub.setGravity(Gravity.CENTER); sub.setPadding(0,dp(8),0,dp(20)); splash.addView(sub);
        TextView line=new TextView(this); line.setText("Your words. Your language. Your style."); line.setTextColor(0xFFE8EDF4); line.setTextSize(16); line.setGravity(Gravity.CENTER); splash.addView(line);
        TextView by=new TextView(this); by.setText("DEVELOPED BY SHEHZAD"); by.setTextColor(GOLD); by.setTextSize(13); by.setTypeface(null,Typeface.BOLD); by.setGravity(Gravity.CENTER); by.setPadding(0,dp(42),0,0); splash.addView(by);
        setContentView(splash);
        new Handler(Looper.getMainLooper()).postDelayed(()->{if(!isFinishing()&&!isDestroyed())showDashboard();},1100);
    }

    /** Fixed dashboard: no ScrollView. Compact cells scale to the usable display height. */
    private void showDashboard(){
        final int screenDp=(int)(getResources().getDisplayMetrics().heightPixels/getResources().getDisplayMetrics().density);
        final boolean compact=screenDp<720;
        final int pad=compact?10:14;
        page=new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(pad),dp(compact?6:10),dp(pad),dp(8));
        page.setBackgroundColor(BG);

        LinearLayout head=new LinearLayout(this);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView title=new TextView(this);
        title.setText("Shehzad Urdu Keyboard");
        title.setTextColor(Color.BLACK);
        title.setTextSize(compact?21:24);
        title.setTypeface(null,Typeface.BOLD);
        head.addView(title,new LinearLayout.LayoutParams(0,-2,1));
        TextView menu=new TextView(this);
        menu.setText("⋮"); menu.setTextSize(27);menu.setTextColor(Color.BLACK);
        menu.setGravity(Gravity.CENTER);menu.setContentDescription("Settings");
        menu.setOnClickListener(v->startActivity(new Intent(this,SettingsActivity.class)));
        head.addView(menu,new LinearLayout.LayoutParams(dp(42),dp(42)));
        page.addView(head,new LinearLayout.LayoutParams(-1,dp(compact?46:54)));

        compactBanner("✦", "Explore keyboard themes", "Explore", v->startActivity(new Intent(this,SettingsActivity.class)),compact);
        compactBanner("⌨", "Enable and select keyboard", "Set up", v->showKeyboardSetup(),compact);

        LinearLayout grid=new LinearLayout(this);grid.setOrientation(LinearLayout.VERTICAL);
        compactRow(grid,"▧","Urdu Editor",v->startActivity(new Intent(this,UrduEditorActivity.class)),"＋","Create Urdu Post",v->startActivity(new Intent(this,UrduEditorActivity.class)),compact);
        compactRow(grid,"غزل","Urdu Ghazals",v->openUrl("https://urdupoetrycorner.com/"),"▤","Urdu Books",v->openUrl("https://openlibrary.org/"),compact);
        compactRow(grid,"⌨","Keyboard Layouts",v->startActivity(new Intent(this,com.roalyr.customkeyboardengine.ActivityMain.class)),"▣","Clipboard History",v->startActivity(new Intent(this,ClipboardHistoryActivity.class)),compact);
        page.addView(grid,new LinearLayout.LayoutParams(-1,0,compact?2.8f:3.2f));

        LinearLayout editor=new LinearLayout(this);editor.setOrientation(LinearLayout.VERTICAL);
        editor.setPadding(dp(10),dp(8),dp(10),dp(8));
        editor.setBackground(round(Color.WHITE,dp(18)));
        preview=new EditText(this);
        android.graphics.Typeface nf=FontHelper.urdu(this);
        if(nf!=null)preview.setTypeface(nf);
        preview.setText("یہاں اردو میں ٹائپ کریں۔");
        preview.setTextSize(compact?18:21);
        preview.setTextColor(Color.BLACK);
        preview.setGravity(Gravity.RIGHT|Gravity.TOP);
        preview.setPadding(dp(12),dp(8),dp(12),dp(8));
        preview.setBackground(round(0xFFF7F7F7,dp(14)));
        preview.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        editor.addView(preview,new LinearLayout.LayoutParams(-1,-1));
        LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(-1,0,compact?1.1f:1.7f);
        ep.setMargins(0,dp(5),0,dp(5));page.addView(editor,ep);

        LinearLayout bottom=new LinearLayout(this);
        bottom.setGravity(Gravity.CENTER_VERTICAL);
        bottom.setBackground(round(Color.WHITE,dp(18)));
        bottomTab(bottom,"▢","Copy",v->copyText());
        bottomTab(bottom,"⊖","Disable",v->openInputMethodPicker());
        bottomTab(bottom,"♧","Share",v->shareText());
        bottomTab(bottom,"▣","Create Post",v->startActivity(new Intent(this,UrduEditorActivity.class)));
        page.addView(bottom,new LinearLayout.LayoutParams(-1,dp(compact?62:72)));
        setContentView(page);
    }

    private void compactBanner(String icon,String label,String button,View.OnClickListener click,boolean compact){
        LinearLayout bar=new LinearLayout(this);bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(12),0,dp(9),0);bar.setBackground(round(NAVY,dp(16)));
        TextView mark=new TextView(this);mark.setText(icon);mark.setTextColor(Color.WHITE);mark.setTextSize(22);
        mark.setGravity(Gravity.CENTER);bar.addView(mark,new LinearLayout.LayoutParams(dp(36),-1));
        TextView text=new TextView(this);text.setText(label);text.setTextColor(Color.WHITE);
        text.setTextSize(compact?13:15);text.setMaxLines(2);
        bar.addView(text,new LinearLayout.LayoutParams(0,-2,1));
        Button action=new Button(this);action.setText(button);action.setAllCaps(false);
        action.setTextSize(compact?12:14);action.setTextColor(NAVY);
        action.setBackgroundTintList(ColorStateList.valueOf(GOLD));action.setOnClickListener(click);
        bar.addView(action,new LinearLayout.LayoutParams(dp(compact?88:98),dp(compact?43:48)));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(compact?58:68));
        lp.bottomMargin=dp(6);page.addView(bar,lp);
    }

    private void compactRow(LinearLayout grid,String leftIcon,String leftTitle,View.OnClickListener leftClick,
                            String rightIcon,String rightTitle,View.OnClickListener rightClick,boolean compact){
        LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.HORIZONTAL);
        compactTile(row,leftIcon,leftTitle,leftClick,compact);
        compactTile(row,rightIcon,rightTitle,rightClick,compact);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,0,1);
        lp.bottomMargin=dp(5);grid.addView(row,lp);
    }

    private void compactTile(LinearLayout row,String icon,String label,View.OnClickListener click,boolean compact){
        LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER);tile.setBackground(round(Color.WHITE,dp(18)));
        TextView glyph=new TextView(this);glyph.setText(icon);glyph.setTextColor(0xFF4389B8);
        glyph.setTextSize(compact?24:30);glyph.setGravity(Gravity.CENTER);tile.addView(glyph);
        TextView name=new TextView(this);name.setText(label);name.setTextColor(Color.BLACK);
        name.setTextSize(compact?12:14);name.setTypeface(null,Typeface.BOLD);
        name.setGravity(Gravity.CENTER);name.setMaxLines(1);tile.addView(name);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,1);
        lp.setMargins(dp(3),0,dp(3),0);row.addView(tile,lp);tile.setOnClickListener(click);
    }

    private void bottomTab(LinearLayout row,String glyph,String label,View.OnClickListener click){
        LinearLayout tab=new LinearLayout(this);tab.setOrientation(LinearLayout.VERTICAL);
        tab.setGravity(Gravity.CENTER);tab.setContentDescription(label);
        TextView symbol=new TextView(this);symbol.setText(glyph);symbol.setTextSize(24);
        symbol.setTextColor(NAVY);symbol.setGravity(Gravity.CENTER);tab.addView(symbol);
        TextView caption=new TextView(this);caption.setText(label);caption.setTextSize(11);
        caption.setTextColor(Color.BLACK);caption.setGravity(Gravity.CENTER);tab.addView(caption);
        row.addView(tab,new LinearLayout.LayoutParams(0,-1,1));tab.setOnClickListener(click);
    }

    private void openInputMethodPicker(){
        InputMethodManager imm=(InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
        if(imm!=null)imm.showInputMethodPicker();
        else toast("Input method picker unavailable");
    }

    private void showKeyboardSetup(){
        new android.app.AlertDialog.Builder(this).setTitle("Set up Shehzad Urdu Keyboard")
          .setMessage("Step 1: Enable Shehzad Urdu Keyboard in Android keyboard settings.\n\nStep 2: Return here and tap Select Keyboard to choose it.")
          .setPositiveButton("Open keyboard settings",(d,w)->{try{startActivity(new Intent(Settings.ACTION_INPUT_METHOD_SETTINGS));}catch(Exception e){toast("Please open Android Settings > System > Languages & input > On-screen keyboard.");}})
          .setNeutralButton("Select Keyboard",(d,w)->{InputMethodManager imm=(InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);if(imm!=null)imm.showInputMethodPicker();})
          .setNegativeButton("Cancel",null).show();
    }
    private void banner(String icon,String heading,String detail,String button,View.OnClickListener click){
        LinearLayout box=new LinearLayout(this); box.setGravity(Gravity.CENTER_VERTICAL); box.setPadding(dp(16),dp(16),dp(14),dp(16)); box.setBackground(round(NAVY,dp(24)));
        TextView ic=new TextView(this); ic.setText(icon); ic.setTextColor(Color.WHITE); ic.setTextSize(30); ic.setGravity(Gravity.CENTER); box.addView(ic,new LinearLayout.LayoutParams(dp(48),-2));
        LinearLayout texts=new LinearLayout(this); texts.setOrientation(1); texts.setPadding(dp(8),0,dp(8),0);
        TextView h=new TextView(this); h.setText(heading); h.setTextColor(Color.WHITE); h.setTextSize(17); h.setTypeface(null,Typeface.BOLD); texts.addView(h);
        TextView d=new TextView(this); d.setText(detail); d.setTextColor(0xFFE5EAF0); d.setTextSize(13); texts.addView(d); box.addView(texts,new LinearLayout.LayoutParams(0,-2,1));
        Button b=new Button(this); b.setText(button); b.setAllCaps(false); b.setTextColor(NAVY); b.setBackgroundTintList(ColorStateList.valueOf(GOLD)); box.addView(b,new LinearLayout.LayoutParams(dp(102),dp(48))); b.setOnClickListener(click); page.addView(box);
    }
    private LinearLayout makeRow(){LinearLayout r=new LinearLayout(this);r.setOrientation(0);return r;}
    private void feature(LinearLayout row,String icon,String name,String sub,View.OnClickListener click){
        LinearLayout card=new LinearLayout(this);card.setOrientation(1);card.setGravity(Gravity.CENTER);card.setPadding(dp(8),dp(16),dp(8),dp(14));card.setBackground(round(Color.WHITE,dp(25)));
        TextView i=new TextView(this);i.setText(icon);i.setTextColor(0xFF4389B8);i.setTextSize(38);i.setGravity(Gravity.CENTER);i.setTypeface(null,Typeface.BOLD);card.addView(i,new LinearLayout.LayoutParams(-1,dp(82)));
        TextView t=new TextView(this);t.setText(name);t.setTextColor(Color.BLACK);t.setTextSize(16);t.setGravity(Gravity.CENTER);t.setTypeface(null,Typeface.BOLD);card.addView(t);
        TextView st=new TextView(this);st.setText(sub);st.setTextColor(0xFF777777);st.setTextSize(11);st.setGravity(Gravity.CENTER);card.addView(st);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(148),1);lp.setMargins(dp(3),0,dp(3),0);row.addView(card,lp);card.setOnClickListener(click);
    }
    private void action(LinearLayout row,String label,View.OnClickListener click){Button b=new Button(this);b.setText(label);b.setAllCaps(false);b.setTextSize(12);b.setOnClickListener(click);row.addView(b,new LinearLayout.LayoutParams(0,dp(52),1));}
    private void copyText(){String s=preview.getText().toString();((android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Urdu text",s));toast("Text copied");}
    private void shareText(){Intent i=new Intent(Intent.ACTION_SEND);i.setType("text/plain");i.putExtra(Intent.EXTRA_TEXT,preview.getText().toString());startActivity(Intent.createChooser(i,"Share Urdu text"));}
    private GradientDrawable round(int color,int radius){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(radius);return d;}
    private GradientDrawable gradient(int a,int b,int radius){GradientDrawable d=new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{a,b});d.setCornerRadius(radius);return d;}
    private GradientDrawable circle(int color){GradientDrawable d=round(color,dp(1000));d.setStroke(dp(2),0x55FFFFFF);return d;}
    private void addGap(int h){View v=new View(this);page.addView(v,new LinearLayout.LayoutParams(1,dp(h)));}
    private void addGapTo(LinearLayout l,int h){View v=new View(this);l.addView(v,new LinearLayout.LayoutParams(1,dp(h)));}
    private int dp(float x){return (int)(x*getResources().getDisplayMetrics().density+.5f);}
    private void openUrl(String url){
        try{startActivity(new Intent(Intent.ACTION_VIEW,android.net.Uri.parse(url)));}
        catch(Exception e){toast("Browser not found");}
    }
    private void toast(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
}
