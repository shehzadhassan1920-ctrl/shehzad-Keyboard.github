# Adds the "enable keyboard" guide over the main screen. Run inside ShehzadUrduKeyboard/.
import re, sys
F = 'app/src/main/java/pk/shehzad/urdukeyboard/MainActivity.java'
s = open(F, encoding='utf-8').read()

METHODS = r'''    private android.widget.FrameLayout guide;
    private boolean guideLater;

    @Override public void onWindowFocusChanged(boolean focus){
        super.onWindowFocusChanged(focus);
        if(focus&&page!=null&&page.isAttachedToWindow())updateGuide();
    }

    private boolean keyboardEnabled(){
        InputMethodManager imm=(InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
        if(imm!=null)for(android.view.inputmethod.InputMethodInfo i:imm.getEnabledInputMethodList())
            if(i.getPackageName().equals(getPackageName()))return true;
        return false;
    }

    private boolean keyboardSelected(){
        String id=Settings.Secure.getString(getContentResolver(),Settings.Secure.DEFAULT_INPUT_METHOD);
        return id!=null&&id.startsWith(getPackageName()+"/");
    }

    private void hideGuide(){
        if(guide!=null){((android.view.ViewGroup)guide.getParent()).removeView(guide);guide=null;}
        if(android.os.Build.VERSION.SDK_INT>=31&&page!=null)page.setRenderEffect(null);
    }

    private void updateGuide(){
        hideGuide();
        final boolean enabled=keyboardEnabled();
        if(guideLater||(enabled&&keyboardSelected()))return;
        if(android.os.Build.VERSION.SDK_INT>=31)
            page.setRenderEffect(android.graphics.RenderEffect.createBlurEffect(9f,9f,android.graphics.Shader.TileMode.CLAMP));
        guide=new android.widget.FrameLayout(this);
        guide.setBackgroundColor(0xA6000000);
        guide.setClickable(true);

        LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(round(0xFFD2D8CC,dp(28)));

        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        top.setPadding(dp(20),dp(24),dp(16),dp(24));
        android.widget.Switch toggle=new android.widget.Switch(this);
        toggle.setClickable(false);toggle.setChecked(enabled);toggle.setScaleX(1.35f);toggle.setScaleY(1.35f);
        top.addView(toggle);
        TextView label=new TextView(this);
        label.setText(enabled?"Tap to Select Urdu Keyboard":"Tap to Enable Urdu Keyboard");
        label.setTextColor(Color.BLACK);label.setTextSize(18);label.setPadding(dp(22),0,0,0);
        top.addView(label,new LinearLayout.LayoutParams(0,-2,1));
        top.setOnClickListener(v->{
            if(enabled){openInputMethodPicker();return;}
            try{startActivity(new Intent(Settings.ACTION_INPUT_METHOD_SETTINGS));}
            catch(Exception e){toast("Please open Android keyboard settings.");}
        });
        card.addView(top);

        LinearLayout body=new LinearLayout(this);body.setOrientation(LinearLayout.VERTICAL);
        body.setBackground(round(Color.WHITE,dp(28)));body.setPadding(dp(16),0,dp(16),dp(14));

        // Curved arrow from the message up to the toggle.
        View arrow=new View(this){
            @Override protected void onDraw(android.graphics.Canvas c){
                android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                p.setColor(Color.BLACK);p.setStyle(android.graphics.Paint.Style.STROKE);
                p.setStrokeWidth(dp(3));p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                float x=dp(30),y=dp(8),h=getHeight();
                android.graphics.Path a=new android.graphics.Path();
                a.moveTo(dp(78),h-dp(8));a.cubicTo(dp(4),h-dp(18),0,h*.4f,x,y);
                a.moveTo(x-dp(13),y+dp(8));a.lineTo(x,y);a.lineTo(x+dp(2),y+dp(16));
                c.drawPath(a,p);
                p.setStyle(android.graphics.Paint.Style.FILL);c.drawCircle(dp(78),h-dp(8),dp(5),p);
            }
        };
        body.addView(arrow,new LinearLayout.LayoutParams(-1,dp(110)));

        TextView tip=new TextView(this);
        android.text.SpannableString t=new android.text.SpannableString(
            enabled?"Now SELECT This Keyboard\nFrom The List":"To Use This Keyboard\nENABLE From Toggle");
        String key=enabled?"SELECT":"ENABLE";int at=t.toString().indexOf(key);
        t.setSpan(new android.text.style.ForegroundColorSpan(0xFF2E7D45),at,at+key.length(),0);
        tip.setText(t);tip.setTextColor(Color.BLACK);tip.setTextSize(22);
        tip.setTypeface(null,Typeface.BOLD);tip.setGravity(Gravity.CENTER);
        body.addView(tip);

        TextView later=new TextView(this);later.setText("Later");later.setTextSize(15);
        later.setTextColor(0xFF6B7280);later.setGravity(Gravity.CENTER);later.setPadding(0,dp(18),0,dp(6));
        later.setOnClickListener(v->{guideLater=true;hideGuide();});
        body.addView(later);
        card.addView(body);

        android.widget.FrameLayout.LayoutParams lp=new android.widget.FrameLayout.LayoutParams(-1,-2,Gravity.CENTER);
        lp.setMargins(dp(14),0,dp(14),0);
        guide.addView(card,lp);
        addContentView(guide,new android.view.ViewGroup.LayoutParams(-1,-1));
    }

    // The "Set up" button opens the same guide.
    private void showKeyboardSetup(){
        if(keyboardEnabled()&&keyboardSelected()){toast("Keyboard is already set up");return;}
        guideLater=false;updateGuide();
    }
'''

anchor = '        setContentView(page);\n    }'
if anchor not in s: sys.exit('Main screen not found')
s = s.replace(anchor, '        setContentView(page);\n        page.post(this::updateGuide);\n    }', 1)
s, n = re.subn(r'    private void showKeyboardSetup\(\)\{.*?\.show\(\);\n    \}\n', lambda m: METHODS, s, flags=re.S)
if n != 1: sys.exit('Set up method not found')
open(F, 'w', encoding='utf-8').write(s)
