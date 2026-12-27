# Templates de email do Supabase Auth da UnLibrary, mesma identidade do
# site e do hook (site/api/_modelo-email.js): fundo escuro, dourado,
# selo "Un", serifada editorial. Gera /tmp/auth_config.json pra aplicar
# via Management API: PATCH /v1/projects/<ref>/config/auth
import json

def modelo(sobrelinha, titulo, destaque, corpo, botao):
    # Preheader escondido: a linha que a caixa de entrada mostra ao
    # lado do assunto (sem ele o cliente pesca texto qualquer).
    previa = f"{titulo} {destaque} — UnLibrary, clássicos na grafia de hoje."
    acao = f'''{acao}''' if botao else ""
    return f'''<div style="display:none;max-height:0;overflow:hidden;mso-hide:all">{previa}&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;</div><div style="background:#0c1510;padding:36px 16px;font-family:Arial,Helvetica,sans-serif">
<div style="max-width:560px;margin:0 auto;background:#14231a;border:1px solid #2a4234;border-radius:20px;padding:14px">
<div style="border:1px solid rgba(217,164,65,.35);border-radius:14px;padding:38px 36px 34px;text-align:center">
<div style="width:64px;height:64px;line-height:64px;border-radius:50%;background:#d9a441;color:#171408;font-family:Georgia,'Times New Roman',serif;font-style:italic;font-weight:bold;font-size:24px;text-align:center;margin:0 auto 18px">Un</div>
<p style="margin:0 0 10px;font-family:'Courier New',monospace;font-size:11px;letter-spacing:3px;color:#d9a441;text-transform:uppercase">{sobrelinha}</p>
<h1 style="margin:0 0 16px;font-family:Georgia,'Times New Roman',serif;font-size:33px;line-height:1.12;color:#ece5d3">{titulo} <em style="color:#d9a441">{destaque}</em></h1>
<p style="margin:0;font-size:16px;line-height:1.65;color:#b3ab94">{corpo}</p>
<p style="margin:30px 0 8px"><a href="{{{{ .ConfirmationURL }}}}" style="display:inline-block;background:#d9a441;color:#171408;text-decoration:none;font-weight:bold;font-size:16px;padding:16px 34px;border-radius:999px">{botao}</a></p>
<p style="margin:14px 0 0;font-size:12.5px;line-height:1.6;color:#8d8570">Se o botão não abrir, copia este endereço no navegador:<br><a href="{{{{ .ConfirmationURL }}}}" style="color:#d9a441;word-break:break-all">{{{{ .ConfirmationURL }}}}</a></p>
<p style="margin:28px 0 0;padding-top:20px;border-top:1px solid #2a4234;font-size:13px;line-height:1.6;color:#8d8570">Se não foi você que pediu, ignora este email. Nada muda na sua conta.</p>
</div></div>
<p style="text-align:center;margin:20px 0 0;font-family:Georgia,'Times New Roman',serif;font-style:italic;font-size:14px;color:#8d8570">UnLibrary · os clássicos, sem ortografia antiga no caminho</p>
</div>'''

config = {
 "site_url": "https://unlib.vercel.app",
 "uri_allow_list": "https://unlib.vercel.app/**,https://unlibrary-principal-team1.vercel.app/**",
 "mailer_subjects_confirmation": "Falta um toque: confirme sua conta na UnLibrary",
 "mailer_templates_confirmation_content": modelo(
   "Falta um toque", "Conta criada.", "Confirma o email e a estante é sua.",
   "Sua conta na UnLibrary já existe. Confirma o email pra guardar livros na sua estante e mandar suas leituras pro Kindle.",
   "Confirmar minha conta"),
 "mailer_subjects_invite": "Você foi convidado pra UnLibrary",
 "mailer_templates_invite_content": modelo(
   "Um convite", "Os clássicos,", "na sua estante.",
   "Alguém convidou você para a UnLibrary, a biblioteca de clássicos com a ortografia atualizada. Aceite o convite e crie sua senha.",
   "Aceitar o convite"),
 "mailer_subjects_recovery": "Senha nova pra voltar à sua estante · UnLibrary",
 "mailer_templates_recovery_content": modelo(
   "Senha nova", "Esqueceu a senha?", "A gente resolve.",
   "Você pediu pra redefinir a senha da sua conta na UnLibrary. Toca no botão, escolhe a senha nova e volta pra sua estante.",
   "Criar senha nova"),
 "mailer_subjects_magic_link": "Seu link de entrada na UnLibrary",
 "mailer_templates_magic_link_content": modelo(
   "Entrada direta", "Entre", "sem senha.",
   "Toca no botão pra entrar na sua conta da UnLibrary. O link vale por pouco tempo e só funciona uma vez.",
   "Entrar na UnLibrary"),
 "mailer_subjects_email_change": "Confirme a troca de email na UnLibrary",
 "mailer_templates_email_change_content": modelo(
   "Troca de email", "Confirme", "seu email novo.",
   "Você pediu pra trocar o email da sua conta na UnLibrary. Confirma pra concluir a troca.",
   "Confirmar troca de email"),
 "mailer_subjects_reauthentication": "Seu código da UnLibrary",
 "mailer_templates_reauthentication_content": modelo(
   "Confirmação", "Confirme", "que é você.",
   "Usa este código pra confirmar a ação na sua conta da UnLibrary:<br><br><span style=\"font-family:'Courier New',monospace;font-size:30px;letter-spacing:6px;color:#ece5d3\">{{ .Token }}</span>",
   None),
}
open('/tmp/auth_config.json', 'w', encoding='utf-8').write(json.dumps(config))
print('config gerada', len(config))
