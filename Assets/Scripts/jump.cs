using UnityEngine.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class JumpScript : MonoBehaviour
{
    [Min(1f)] public float maxJumpForce;
    [Min(0f)] public float jumpForceIncreaseRate;
    [Min(0f)] public float jumpForceDecreaseRate;
    public GameObject effect;
    public Vector2 jumpDirection;
    public float currentJumpForce;
    public Animator animator;
    public TextMeshProUGUI scoretext;
    public TextMeshProUGUI highscoretext;
    public Slider slider;

    private const float MinimumCharge = 1f;
    private const float MinimumJumpForce = 2.5f;
    private const float MinimumSupportNormal = 0.7f;
    // Preserve the launch speed tuned for the scene's original (0.5, 0.5) direction.
    private const float JumpImpulseScale = 0.7071068f;
    private const string HighScoreKey = "HighScore";

    private readonly ContactPoint2D[] contacts = new ContactPoint2D[8];
    private Rigidbody2D rb;
    private Animator cameraAnim;
    private WoodenScoreHud scoreHud;
    private RunPauseMenu pauseMenu;
    private AudioSource audioEffects;
    private FlightStreaks flightStreaks;
    private bool showFlightStreaks;
    private float flightDirection;
    private AudioClip jumpSound;
    private AudioClip carrotSound;
    private int highScore;
    private int score;
    private bool isIncreasing = true;
    private bool isGrounded;
    private bool isCharging;
    private bool chargingWithSpace;
    private bool jumpQueued;
    private bool hasJumped;
    private bool restarting;
    private bool usedRewardedRevive;
    private RunAds ads;
    private Collider2D lastSupport;
    private MoveObjectY lastMotion;
    private float lastSupportX;


    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        animator = GetComponent<Animator>();
        highScore = PlayerPrefs.GetInt(HighScoreKey);
        Canvas canvas = slider.GetComponentInParent<Canvas>();
        scoreHud = canvas.gameObject.AddComponent<WoodenScoreHud>();
        scoreHud.Initialize(canvas, score, highScore);
        pauseMenu = canvas.gameObject.AddComponent<RunPauseMenu>();
        pauseMenu.Initialize();
        ads = gameObject.AddComponent<RunAds>();
        audioEffects = gameObject.AddComponent<AudioSource>();
        audioEffects.playOnAwake = false;
        RunFeedback.StartMusic();
        flightStreaks = new FlightStreaks(GetComponent<SpriteRenderer>());
        jumpSound = Resources.Load<AudioClip>("RabbitFeedback/SoftJump");
        carrotSound = Resources.Load<AudioClip>("RabbitFeedback/CarrotCrunch");
        scoretext.gameObject.SetActive(false);
        highscoretext.gameObject.SetActive(false);
        if (Camera.main != null)
        {
            cameraAnim = Camera.main.GetComponent<Animator>();
        }
    }

    void Update()
    {
        if (Time.timeScale == 0f)
        {
            ResetCharge();
            slider.value = currentJumpForce;
            return;
        }

        if (isGrounded && !isCharging && (Input.GetKeyDown(KeyCode.Space) ||
            (Input.GetMouseButtonDown(0) && !pauseMenu.BlocksJump(Input.mousePosition))))
        {
            chargingWithSpace = Input.GetKeyDown(KeyCode.Space);
            isCharging = true;
        }

        if (isCharging && (chargingWithSpace ? Input.GetKey(KeyCode.Space) : Input.GetMouseButton(0)))
        {
            float target = isIncreasing ? maxJumpForce : MinimumCharge;
            float rate = isIncreasing ? jumpForceIncreaseRate : jumpForceDecreaseRate;
            currentJumpForce = Mathf.MoveTowards(currentJumpForce, target, rate * Time.deltaTime);
            if (currentJumpForce == target)
            {
                isIncreasing = !isIncreasing;
            }
        }

        if (isCharging && (chargingWithSpace ? Input.GetKeyUp(KeyCode.Space) : Input.GetMouseButtonUp(0)))
        {
            jumpQueued = true;
            isCharging = false;
        }

        slider.value = currentJumpForce;
    }

    void FixedUpdate()
    {
        isGrounded = TryGetSupportVelocity(out Vector2 supportVelocity);
        if (!isGrounded)
        {
            ResetCharge();
            return;
        }

        if (!jumpQueued)
        {
            rb.velocity = supportVelocity;
            return;
        }

        float force = Mathf.Clamp(currentJumpForce, Mathf.Min(MinimumJumpForce, maxJumpForce), maxJumpForce);
        // A given charge produces the same trajectory from either end of a platform's path.
        rb.velocity = LaunchVelocity(force, rb.mass);
        showFlightStreaks = Mathf.InverseLerp(slider.minValue, slider.maxValue, currentJumpForce) > 1f / 3f;
        flightDirection = Mathf.Sign(jumpDirection.x);
        PlayEffect(jumpSound);
        animator.SetBool("isJump", true);
        hasJumped = true;
        isGrounded = false;
        ResetCharge();
    }

    private void LateUpdate()
    {
        flightStreaks?.Update(showFlightStreaks && hasJumped, flightDirection);
    }

    internal Vector2 LaunchVelocity(float force, float mass)
    {
        return jumpDirection.normalized * (force * JumpImpulseScale / mass);
    }

    private void PlayEffect(AudioClip clip)
    {
        if (clip != null && RunFeedback.SoundEnabled)
        {
            audioEffects.PlayOneShot(clip);
        }
    }

    private void ResetCharge()
    {
        jumpQueued = false;
        isCharging = false;
        isIncreasing = true;
        currentJumpForce = MinimumCharge;
    }

    private bool TryGetSupportVelocity(out Vector2 velocity)
    {
        int count = rb.GetContacts(contacts);
        for (int i = 0; i < count; i++)
        {
            if (TryReadSupport(contacts[i], out velocity))
            {
                return true;
            }
        }

        velocity = Vector2.zero;
        return false;
    }

    private bool TryReadSupport(ContactPoint2D contact, out Vector2 velocity, bool notifyLanding = false)
    {
        velocity = Vector2.zero;
        bool playerIsCollider = contact.collider.attachedRigidbody == rb;
        Collider2D playerCollider = playerIsCollider ? contact.collider : contact.otherCollider;
        Collider2D platform = playerIsCollider ? contact.otherCollider : contact.collider;
        Vector2 normal = contact.normal;
        // The player is a box. Use its center to orient the normal toward the player.
        if (Vector2.Dot(normal, (Vector2)playerCollider.bounds.center - contact.point) < 0f)
        {
            normal = -normal;
        }
        if (normal.y < MinimumSupportNormal || !platform.CompareTag("Platform"))
        {
            return false;
        }

        MoveObjectY motion = platform.GetComponent<MoveObjectY>();
        if (motion != null)
        {
            if (motion.IsBroken)
            {
                return false;
            }
            velocity = motion.StepVelocity;
        }
        else if (platform.attachedRigidbody != null)
        {
            velocity = platform.attachedRigidbody.GetPointVelocity(contact.point);
        }
        if (rb.velocity.y > velocity.y + 0.1f)
        {
            return false;
        }
        if (lastSupport != platform)
        {
            if (lastMotion != null) lastMotion.HeldForRevive = false;
            lastSupport = platform;
            lastMotion = motion;
            if (motion != null) motion.HeldForRevive = true;
        }
        lastSupportX = platform.bounds.center.x;
        if (notifyLanding && motion != null)
        {
            motion.Land();
        }
        return true;
    }

    void OnCollisionEnter2D(Collision2D collision)
    {
        SettleOnPlatform(collision);
    }

    void OnCollisionStay2D(Collision2D collision)
    {
        SettleOnPlatform(collision);
    }

    private void SettleOnPlatform(Collision2D collision)
    {
        for (int i = 0; i < collision.contactCount; i++)
        {
            if (!TryReadSupport(collision.GetContact(i), out Vector2 supportVelocity, notifyLanding: true))
            {
                continue;
            }

            rb.velocity = new Vector2(supportVelocity.x, rb.velocity.y);
            isGrounded = true;
            if (hasJumped)
            {
                hasJumped = false;
                showFlightStreaks = false;
                if (cameraAnim != null)
                {
                    cameraAnim.SetTrigger("Shake");
                }
                animator.SetBool("isJump", false);
            }
            return;
        }
    }

    private Collider2D ReviveTarget()
    {
        if (lastSupport == null) return null;
        if (lastSupport.isActiveAndEnabled && (lastMotion == null || lastMotion.CanRevive))
            return lastSupport;
        Collider2D next = null;
        foreach (var platform in FindObjectsOfType<MoveObjectY>())
        {
            if (!platform.CanRevive || platform.transform.position.x <= lastSupportX) continue;
            foreach (var surface in platform.GetComponents<Collider2D>())
                if (surface.enabled && !surface.isTrigger &&
                    (next == null || surface.bounds.center.x < next.bounds.center.x)) next = surface;
        }
        return next;
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        if (restarting)
        {
            return;
        }

        if (other.CompareTag("Respawn"))
        {
            Scene scene = gameObject.scene;
            int buildIndex = scene.buildIndex;
            if (buildIndex < 0 || buildIndex >= SceneManager.sceneCountInBuildSettings)
            {
                Debug.LogError($"Cannot restart '{scene.path}': enable this scene in the active Build Profile's Scene List.", this);
                return;
            }

            restarting = true;
            Collider2D target = !usedRewardedRevive && score >= 6 && ads.Ready ? ReviveTarget() : null;
            if (target != null)
            {
                pauseMenu.OfferRevive(() => ads.Show(result =>
                {
                    if (result == RunAds.Result.Error) { pauseMenu.VideoUnavailable(); return; }
                    pauseMenu.EndOffer();
                    if (result != RunAds.Result.Earned || target == null) { SceneManager.LoadScene(buildIndex); return; }
                    usedRewardedRevive = true;
                    Bounds playerBounds = GetComponent<Collider2D>().bounds;
                    rb.position += new Vector2(target.bounds.center.x - playerBounds.center.x,
                        target.bounds.max.y - playerBounds.min.y + 0.01f);
                    rb.velocity = Vector2.zero;
                    restarting = hasJumped = showFlightStreaks = false;
                    animator.SetBool("isJump", false);
                    ResetCharge();
                }), () => { pauseMenu.EndOffer(); SceneManager.LoadScene(buildIndex); });
            }
            else SceneManager.LoadScene(buildIndex);
            return;
        }

        if (!other.CompareTag("Coin") || !other.gameObject.activeInHierarchy)
        {
            return;
        }

        other.gameObject.SetActive(false);
        Destroy(other.gameObject);
        score++;
        PlayEffect(carrotSound);

        bool newRecord = score > highScore;
        if (newRecord)
        {
            highScore = score;
            PlayerPrefs.SetInt(HighScoreKey, highScore);
            PlayerPrefs.Save();
        }

        if (effect != null)
        {
            GameObject instance = Instantiate(effect, transform);
            instance.SetActive(true);
        }
        scoreHud.SetScores(score, highScore, newRecord);
    }
}
