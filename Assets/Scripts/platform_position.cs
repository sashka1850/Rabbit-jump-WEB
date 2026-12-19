using System.Collections.Generic;
using UnityEngine;

[DefaultExecutionOrder(-150)]
public class PlatformMover : MonoBehaviour
{
    public GameObject[] platforms;
    public GameObject player;
    public GameObject coin;

    // A nonzero seed reproduces the route during testing.
    [SerializeField] private int seed;
    [SerializeField, Min(8f)] private float aheadOfView = 15f;

    private sealed class Slot
    {
        public MoveObjectY Motion;
        public GameObject Coin;
    }

    private readonly Queue<Slot> activePlatforms = new Queue<Slot>();
    private readonly Queue<Slot> availablePlatforms = new Queue<Slot>();
    private GameObject template;
    private System.Random random;
    private Rigidbody2D playerBody;
    private Camera view;
    private Vector2 launchVelocity;
    private float gravity;
    private Vector2 lastCenter;
    private PlatformMotion lastMotion;
    private float lastHalfWidth;
    private float lastTopOffset;
    private float front;
    private int sequence;
    private PlatformMotion pairMotion;

    private void Start()
    {
        if (platforms == null || platforms.Length == 0 || player == null ||
            !player.TryGetComponent(out JumpScript jump) || !player.TryGetComponent(out playerBody))
        {
            Debug.LogError("Platform generation requires a platform pool and the jumping player.", this);
            enabled = false;
            return;
        }

        var unique = new HashSet<GameObject>();
        foreach (GameObject platform in platforms)
        {
            if (platform == null || !unique.Add(platform) ||
                !platform.TryGetComponent(out MoveObjectY motion) || !motion.isActiveAndEnabled)
            {
                Debug.LogError("Each platform must be assigned once and have an active motion component.", this);
                enabled = false;
                return;
            }
            availablePlatforms.Enqueue(new Slot { Motion = motion });
        }

        // Clone the unmodified scene platform before it receives a coin or crack overlay.
        template = Instantiate(platforms[0], transform);
        template.name = "Inactive platform template";
        template.SetActive(false);
        foreach (Slot slot in availablePlatforms)
        {
            slot.Motion.gameObject.SetActive(false);
        }

        random = seed == 0 ? new System.Random() : new System.Random(seed);
        view = Camera.main;
        launchVelocity = jump.LaunchVelocity(jump.maxJumpForce * 0.95f, playerBody.mass);
        gravity = -Physics2D.gravity.y * playerBody.gravityScale;
        lastCenter = new Vector2(playerBody.position.x, -0.65f);
        lastTopOffset = 0.35f;
        front = lastCenter.x;
        UpdatePool();
    }

    private void FixedUpdate()
    {
        UpdatePool();
    }

    private void UpdatePool()
    {
        float cameraX = view != null ? view.transform.position.x : playerBody.position.x + 7f;
        float halfView = view != null ? view.orthographicSize * view.aspect : 9f;
        float rear = Mathf.Min(cameraX - halfView - 2f, playerBody.position.x - 3f);
        while (activePlatforms.Count > 0 && !activePlatforms.Peek().Motion.HeldForRevive && activePlatforms.Peek().Motion.RightEdge < rear)
        {
            Slot slot = activePlatforms.Dequeue();
            slot.Motion.gameObject.SetActive(false);
            availablePlatforms.Enqueue(slot);
        }

        float visibleRight = cameraX + halfView;
        // The last platform is already at least a few jumps beyond the camera.
        // If the camera is teleported past the route, seed a fresh stretch off-screen.
        if (sequence > 0 && front < visibleRight)
        {
            lastCenter.x += visibleRight - front + 2f;
            front = visibleRight + 2f;
            lastMotion = default;
            lastHalfWidth = 0f;
        }

        float required = Mathf.Max(visibleRight, playerBody.position.x + 10f) + aheadOfView;
        while (front < required)
        {
            PlaceNext();
        }
    }

    private void PlaceNext()
    {
        Slot slot = availablePlatforms.Count > 0 ? availablePlatforms.Dequeue() : new Slot
        {
            Motion = Instantiate(template, transform).GetComponent<MoveObjectY>()
        };
        slot.Motion.gameObject.SetActive(true);

        sequence++;
        PlatformMotion next = ChooseMotion(sequence);
        float difficulty = Mathf.Clamp01((sequence - 3f) / 18f);
        float y = sequence <= 3 || IsSecondOfPair(sequence) ? lastCenter.y
            : Mathf.Clamp(lastCenter.y + Range(-0.14f, 0.16f), -0.85f, -0.48f);
        float desiredMin = sequence == 1 ? 2.7f : Mathf.Lerp(3.2f, 4.8f, difficulty);
        float desiredMax = sequence == 1 ? 3.5f : Mathf.Lerp(4.2f, 6.2f, difficulty);

        float travelX = lastMotion.Travel.x + next.Travel.x;
        float clearance = lastHalfWidth + slot.Motion.HalfWidth + travelX + 0.38f;
        float targetRise = y + slot.Motion.TopOffset - lastCenter.y - lastTopOffset
            + lastMotion.Travel.y + next.Travel.y;
        float reach = ReachAtHeight(targetRise) - travelX - 0.30f;
        if (reach < clearance)
        {
            // Protect the route if tuning changes make a motion pair too demanding.
            next.Travel = Vector2.zero;
            next.Path = PlatformPath.Still;
            travelX = lastMotion.Travel.x;
            clearance = lastHalfWidth + slot.Motion.HalfWidth + travelX + 0.38f;
            y = lastCenter.y;
            reach = ReachAtHeight(slot.Motion.TopOffset - lastTopOffset + lastMotion.Travel.y)
                - travelX - 0.30f;
        }

        float upper = Mathf.Max(clearance, Mathf.Min(desiredMax, reach));
        float lower = Mathf.Clamp(desiredMin, clearance, upper);
        Vector2 center = new Vector2(lastCenter.x + Range(lower, upper), y);
        slot.Motion.Place(center, next);
        EnsureCoin(slot);
        activePlatforms.Enqueue(slot);

        lastCenter = center;
        lastMotion = next;
        lastHalfWidth = slot.Motion.HalfWidth;
        lastTopOffset = slot.Motion.TopOffset;
        front = slot.Motion.RightEdge;
    }

    private float ReachAtHeight(float rise)
    {
        float discriminant = launchVelocity.y * launchVelocity.y - 2f * gravity * rise;
        return discriminant < 0f ? 0f
            : launchVelocity.x * (launchVelocity.y + Mathf.Sqrt(discriminant)) / gravity;
    }

    private PlatformMotion ChooseMotion(int number)
    {
        int beat = number % 12;
        if (number == 14 || (number >= 30 && beat == 6))
        {
            return new PlatformMotion { BreakDelay = number == 14 ? 3.45f : 3.25f };
        }

        if (number == 9 || (number >= 25 && beat == 1))
        {
            int type = number == 9 ? 0 : random.Next(3);
            pairMotion = type == 0 ? Motion(PlatformPath.Vertical, 0f, 0.4f, 4.8f)
                : type == 1 ? Motion(PlatformPath.Horizontal, 0.85f, 0f, 5f)
                : Motion(PlatformPath.Uneven, 0.9f, 0f, 3.75f);
            if (pairMotion.Path == PlatformPath.Uneven)
            {
                pairMotion.OutboundFraction = 0.60f;
                pairMotion.Phase = 0f;
            }
            return pairMotion;
        }

        if (IsSecondOfPair(number))
        {
            PlatformMotion second = pairMotion;
            if (second.Path == PlatformPath.Uneven)
            {
                second.Travel.x = 0.802326f;
                second.OutboundFraction = 2f * second.Travel.x / (0.92f * second.Period);
            }
            return second;
        }

        if (number == 4 || number == 7 || (number >= 31 && beat == 7))
            return Motion(PlatformPath.Vertical, 0f, 0.32f, Range(5f, 6.5f));
        if (number == 6 || (number >= 21 && beat == 9))
            return Motion(PlatformPath.Horizontal, 0.82f, 0f, Range(5f, 6.2f));
        if (number == 13)
            return Motion(PlatformPath.Diagonal, 0.75f, 0.35f, 4.7f);
        if (number == 16)
            return Motion(PlatformPath.Triangle, 0.70f, 0.35f, 5.5f);
        if (number == 18)
            return Motion(PlatformPath.Orbit, 0.75f, 0.35f, 5.6f);
        if (number >= 24 && (beat == 4 || beat == 10))
        {
            PlatformPath path = (PlatformPath)random.Next((int)PlatformPath.Diagonal, (int)PlatformPath.Orbit + 1);
            return Motion(path, Range(0.65f, 0.9f), Range(0.30f, 0.38f), Range(4.8f, 6f));
        }

        return default;
    }

    private static bool IsSecondOfPair(int number)
    {
        return number == 10 || (number >= 26 && number % 12 == 2);
    }

    private PlatformMotion Motion(PlatformPath path, float x, float y, float period)
    {
        return new PlatformMotion { Path = path, Travel = new Vector2(x, y), Period = period, Phase = Range(0f, 1f) };
    }

    private float Range(float min, float max)
    {
        return Mathf.Lerp(min, max, (float)random.NextDouble());
    }

    private void EnsureCoin(Slot slot)
    {
        if (coin == null)
        {
            return;
        }
        if (slot.Coin == null)
        {
            Transform platform = slot.Motion.transform;
            slot.Coin = Instantiate(coin, platform.position, Quaternion.identity, platform);
            slot.Coin.transform.localPosition = platform.InverseTransformVector(Vector3.up * 0.5f);
        }
        slot.Coin.SetActive(true);
    }
}
