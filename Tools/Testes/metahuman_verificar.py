import unreal, json
r = {}
r['subsistema'] = bool(unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)) if hasattr(unreal, 'MetaHumanCharacterEditorSubsystem') else 'classe ausente'
r['wrapper_gerador'] = hasattr(unreal, 'MetaHumanGeneratorSubsystemWrapper')
if r['wrapper_gerador']:
    try:
        r['conteudo_opcional'] = unreal.MetaHumanGeneratorSubsystemWrapper.is_optional_content_installed()
    except Exception as e:
        r['conteudo_opcional'] = 'erro: %s' % e
r['classes'] = [n for n in ('MetaHumanCharacter', 'MetaHumanCharacterEditorBuildParameters', 'MetaHumanCharacterAutoRiggingRequestParams',
                            'MetaHumanDefaultPipelineType', 'MetaHumanCharacterFactoryNew') if hasattr(unreal, n)]
pm = unreal.PluginBlueprintLibrary if hasattr(unreal, 'PluginBlueprintLibrary') else None
if pm:
    r['plugins_ativos'] = [p for p in ('MetaHumanCharacter', 'MetaHumanGenerator', 'AllToolsets', 'MetaHumanSDK', 'MetaHumanCoreTech') if p in pm.get_enabled_plugin_names()]
print('MH_VERIFICAR ' + json.dumps(r, ensure_ascii=False))
