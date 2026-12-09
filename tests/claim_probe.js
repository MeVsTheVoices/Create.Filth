// Copy into kubejs/server_scripts ONLY on a disposable dedicated server.
function probe(server, restore) {
  const type = Java.loadClass
  const ServerPlayer = type('net.minecraft.server.level.ServerPlayer')
  const Profile = type('com.mojang.authlib.GameProfile')
  const Info = type('net.minecraft.server.level.ClientInformation')
  const Listener = type('net.minecraft.server.network.ServerGamePacketListenerImpl')
  const Connection = type('net.minecraft.network.Connection')
  const Flow = type('net.minecraft.network.protocol.PacketFlow')
  const Cookie = type('net.minecraft.server.network.CommonListenerCookie')
  const Hooks = type('dev.architectury.hooks.level.entity.PlayerHooks')
  const Teams = type('dev.ftb.mods.ftbteams.data.TeamManagerImpl')
  const Chunks = type('dev.ftb.mods.ftbchunks.data.ClaimedChunkManagerImpl')
  const ChunkPos = type('dev.ftb.mods.ftblibrary.math.ChunkDimPos')
  const Protection = type('dev.ftb.mods.ftbchunks.api.Protection')
  const Hand = type('net.minecraft.world.InteractionHand')
  const Homes = type('dev.ftb.mods.ftbessentials.util.FTBEPlayerData')

  function check(condition, message) {
    if (!condition) throw new Error(message)
  }
  function run() {
    check(String(server.getWorldData().getLevelName()) === 'brasswater-smoke', 'probe requires a disposable world named brasswater-smoke')
    console.info('BRASSWATER running ' + (restore ? 'restore' : 'create'))
    const level = server.overworld()
    const teams = Teams.INSTANCE
    const chunks = Chunks.getInstance()
    const opac = type('xaero.pac.common.server.api.OpenPACServerAPI').get(server)
    check(!opac.getServerClaimsManager().isClaimable(type('net.minecraft.resources.ResourceLocation').parse('minecraft:overworld')), 'OPAC still offers new overworld claims')
    const aero = type('com.mapter.aeroclaims.config.AeroClaimsConfig')
    check(String(aero.PARTY_PROVIDER.get()) === 'FTB_TEAMS' && String(aero.CLAIM_PROVIDER.get()) === 'FTB_CHUNKS', 'wrong AeroClaims provider')
    function actor(id, name) {
      const profile = new Profile(UUID.fromString(id), name)
      const p = new ServerPlayer(server, level, profile, Info.createDefault())
      p.connection = new Listener(server, new Connection(Flow.SERVERBOUND), p, Cookie.createInitial(profile, false))
      server.getProfileCache().add(profile)
      teams.playerLoggedIn(null, profile.id, name)
      check(!Hooks.isFake(p) && !server.getPlayerList().isOp(profile), 'probe actor must be a non-op, non-fake player')
      return p
    }
    const owner = actor('5f900000-0000-4000-8000-000000000001', 'YardOwner')
    const guest = actor('5f900000-0000-4000-8000-000000000002', 'YardGuest')
    const pos = new BlockPos(576, 70, 576)
    if (!restore) level.setBlockAndUpdate(pos, type('net.minecraft.world.level.block.Blocks').STONE.defaultBlockState())
    const cp = new ChunkPos(level, pos)
    const ownerData = chunks.getOrCreateData(owner)
    const guestData = chunks.getOrCreateData(guest)
    ownerData.updateLimits()
    guestData.updateLimits()
    check(!ownerData.getTeamId().equals(guestData.getTeamId()), 'actors share a team')
    const denied = p => chunks.shouldPreventInteraction(p, Hand.MAIN_HAND, pos, Protection.EDIT_BLOCK, null)
    owner.setPos(576.5, 72, 576.5)
    const source = owner.createCommandSourceStack()
    const dispatcher = server.getCommands().getDispatcher()
    const playerData = Homes.getOrCreate(owner).orElseThrow()
    // Disconnected actors skip Essentials' playerLoggedIn callback, which normally loads their SNBT.
    playerData.load()
    const homes = playerData.homeManager()
    if (!restore) {
      if (chunks.getChunk(cp) != null) {
        check(ownerData.unclaim(source, cp, false, false).isSuccess(), 'cannot reset fixture: claim belongs to someone else')
      }
      check(chunks.getChunk(cp) == null && !denied(guest), 'wilderness must begin unclaimed and editable')
      var claim = ownerData.claim(source, cp, false)
      check(claim.isSuccess(), 'owner could not claim: ' + claim.getResultId())
      check(dispatcher.execute('sethome station', source) === 1, 'sethome failed')
    }
    check(homes.getNames().contains('station'), 'missing Essentials station home')
    owner.setPos(565.5, 72, 576.5)
    check(dispatcher.execute('home station', owner.createCommandSourceStack()) === 1 && owner.getBlockX() === 576, 'home did not return player to station')
    check(chunks.getChunk(cp).getTeamData().getTeamId().equals(ownerData.getTeamId()), 'wrong claim owner')
    check(!denied(owner) && denied(guest), 'expected owner edit and guest denial')
    check(!guestData.unclaim(guest.createCommandSourceStack(), cp, false, false).isSuccess(), 'outsider removed the claim')
    if (restore) {
      var id = type('net.minecraft.resources.ResourceLocation')
      var recipes = server.getRecipeManager()
      for (var recipe of ['quay_silt', 'river_archive', 'echo_encoder', 'mason_survey', 'dispatch_projector', 'retune_projector']) {
        check(recipes.byKey(id.parse('brasswater:' + recipe)).isPresent(), 'missing recipe ' + recipe)
      }
      var copper = recipes.byKey(id.parse('minecraft:copper_ingot')).orElseThrow().value()
      check(copper.getResultItem(level.registryAccess()).count === 9, 'vanilla copper block unpacking was replaced')
      var echoes = type('dev.ftb.mods.ftbechoes.echo.EchoManager').getServerInstance()
      check(echoes.isKnownEcho(id.parse('brasswater:dispatcher')), 'missing station dispatcher')
    }
    console.info('BRASSWATER ' + (restore ? 'RESTORE' : 'CREATE') + ' PASS: station home; owner edit allowed; outsider edit and unclaim denied')
    return 1
  }
  return run()
}
ServerEvents.commandRegistry(event => {
  function queue(ctx, phase) {
    ctx.source.server.persistentData.putString('brasswater_probe', phase)
    return 1
  }
  event.register(event.commands.literal('brasswater_probe_create')
    .requires(source => source.hasPermission(4)).executes(ctx => queue(ctx, 'create')))
  event.register(event.commands.literal('brasswater_probe_restore')
    .requires(source => source.hasPermission(4)).executes(ctx => queue(ctx, 'restore')))
})
ServerEvents.tick(event => {
  const data = event.server.persistentData
  if (!data.contains('brasswater_probe')) return
  const phase = data.getString('brasswater_probe')
  data.remove('brasswater_probe')
  probe(event.server, phase === 'restore')
})
